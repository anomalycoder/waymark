import os
import json
import smtplib
import socket
import threading
import time
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger('email_service')

# In-memory inbox storing actual delivered emails for verification & automated testing
DELIVERED_EMAILS = []
_local_smtp_server = None
INBOX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inbox')
INBOX_FILE = os.path.join(INBOX_DIR, 'delivered_emails.json')

_smtp_lock = threading.Lock()

class LocalSMTPServer:
    """
    Lightweight, embedded SMTP server for local testing and development.
    Listens on TCP 127.0.0.1:1025, accepts standard SMTP connections
    (HELO/EHLO, MAIL FROM, RCPT TO, DATA, QUIT), and records delivered emails.
    """
    def __init__(self, host='127.0.0.1', port=1025):
        self.host = host
        self.port = port
        self.running = False
        self.server_sock = None

    def start(self):
        try:
            self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_sock.bind((self.host, self.port))
            self.server_sock.listen(32)
            self.running = True
            t = threading.Thread(target=self._loop, daemon=True, name="LocalSMTPServerLoop")
            t.start()
            logger.info(f"Local SMTP testing server listening on {self.host}:{self.port}")
            time.sleep(0.1)
            return True
        except Exception as e:
            logger.warning(f"Could not bind LocalSMTPServer on {self.host}:{self.port}: {e}")
            return False

    def stop(self):
        self.running = False
        if self.server_sock:
            try:
                self.server_sock.close()
            except Exception:
                pass

    def _loop(self):
        while self.running:
            try:
                conn, _ = self.server_sock.accept()
                threading.Thread(target=self._handle_client, args=(conn,), daemon=True).start()
            except Exception:
                if not self.running:
                    break

    def _handle_client(self, conn):
        conn.settimeout(20.0)
        try:
            conn.sendall(b"220 TrekMate-Local-SMTP Ready\r\n")
            mail_from = ""
            rcpt_to = []
            data_mode = False
            raw_data = b""

            while self.running:
                line = conn.recv(1024)
                if not line:
                    break

                if data_mode:
                    raw_data += line
                    if b"\r\n.\r\n" in raw_data or raw_data.endswith(b"\r\n."):
                        # Email finished
                        data_mode = False
                        msg_str = raw_data.decode('utf-8', errors='replace')
                        import email
                        parsed_msg = email.message_from_string(msg_str)
                        subject = parsed_msg.get('Subject', '')
                        body = ""
                        if parsed_msg.is_multipart():
                            for part in parsed_msg.walk():
                                payload = part.get_payload(decode=True)
                                if payload:
                                    body += payload.decode('utf-8', errors='replace') + "\n"
                        else:
                            payload = parsed_msg.get_payload(decode=True)
                            body = payload.decode('utf-8', errors='replace') if payload else msg_str
                        with _smtp_lock:
                            entry = {
                                'from': mail_from,
                                'to': rcpt_to,
                                'subject': subject,
                                'body': body or msg_str,
                                'raw': msg_str,
                                'timestamp': time.time(),
                                'delivered': True
                            }
                            DELIVERED_EMAILS.append(entry)
                            try:
                                os.makedirs(INBOX_DIR, exist_ok=True)
                                with open(INBOX_FILE, 'w', encoding='utf-8') as f:
                                    json.dump(DELIVERED_EMAILS, f, indent=2)
                            except Exception as pe:
                                logger.warning(f"Could not persist email: {pe}")
                        logger.info(f"[SMTP Server] Successfully received email for {rcpt_to}")
                        conn.sendall(b"250 2.0.0 OK message queued\r\n")
                        raw_data = b""
                    continue

                cmd_line = line.decode('utf-8', errors='replace').strip()
                cmd = cmd_line[:4].upper()

                if cmd in ('HELO', 'EHLO'):
                    conn.sendall(b"250-TrekMate-Local-SMTP\r\n250 SIZE 10485760\r\n")
                elif cmd == 'MAIL':
                    mail_from = cmd_line[10:].strip(' <>')
                    conn.sendall(b"250 2.1.0 Sender OK\r\n")
                elif cmd == 'RCPT':
                    to_addr = cmd_line[8:].strip(' <>')
                    rcpt_to.append(to_addr)
                    conn.sendall(b"250 2.1.5 Recipient OK\r\n")
                elif cmd == 'DATA':
                    data_mode = True
                    conn.sendall(b"354 Start mail input; end with <CRLF>.<CRLF>\r\n")
                elif cmd == 'RSET':
                    mail_from = ""
                    rcpt_to = []
                    conn.sendall(b"250 2.0.0 OK\r\n")
                elif cmd == 'NOOP':
                    conn.sendall(b"250 2.0.0 OK\r\n")
                elif cmd == 'QUIT':
                    conn.sendall(b"221 2.0.0 Bye\r\n")
                    break
                else:
                    conn.sendall(b"500 5.5.1 Command unrecognized\r\n")
        except Exception as e:
            logger.debug(f"SMTP client handler error: {e}")
        finally:
            try:
                conn.close()
            except Exception:
                pass


def ensure_local_smtp_server(host='127.0.0.1', port=1025):
    """Ensure a local SMTP server is running for local testing/offline environments."""
    global _local_smtp_server
    if _local_smtp_server and _local_smtp_server.running:
        return True

    # Test if port is already listening
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.2)
    try:
        s.connect((host, port))
        s.close()
        return True
    except Exception:
        pass

    _local_smtp_server = LocalSMTPServer(host=host, port=port)
    return _local_smtp_server.start()


def send_email(to_email, subject, body_text, body_html=None, app=None):
    """
    Sends an email using standard SMTP.
    Configured via Flask app configuration or environment variables:
    SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_USE_TLS, MAIL_DEFAULT_SENDER.
    Returns (success: bool, message: str).
    """
    if app:
        smtp_server = app.config.get('SMTP_SERVER', '127.0.0.1')
        smtp_port = int(app.config.get('SMTP_PORT', 1025))
        smtp_user = app.config.get('SMTP_USER', '')
        smtp_password = app.config.get('SMTP_PASSWORD', '')
        use_tls = app.config.get('SMTP_USE_TLS', False)
        sender = app.config.get('MAIL_DEFAULT_SENDER', 'noreply@trekmate.in')
    else:
        smtp_server = os.getenv('SMTP_SERVER', '127.0.0.1')
        smtp_port = int(os.getenv('SMTP_PORT', 1025))
        smtp_user = os.getenv('SMTP_USER', '')
        smtp_password = os.getenv('SMTP_PASSWORD', '')
        use_tls = os.getenv('SMTP_USE_TLS', 'False').lower() in ('true', '1', 'yes')
        sender = os.getenv('MAIL_DEFAULT_SENDER', 'noreply@trekmate.in')

    # Automatically ensure local SMTP server if targeting localhost
    if smtp_server in ('127.0.0.1', 'localhost'):
        ensure_local_smtp_server(smtp_server, smtp_port)

    # Compose message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = to_email

    msg.attach(MIMEText(body_text, 'plain', 'utf-8'))
    if body_html:
        msg.attach(MIMEText(body_html, 'html', 'utf-8'))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=5.0)
        if use_tls:
            server.starttls()
        if smtp_user and smtp_password:
            server.login(smtp_user, smtp_password)

        server.sendmail(sender, [to_email], msg.as_string())
        server.quit()

        logger.info(f"[EmailService] Delivered email to '{to_email}' with subject: '{subject}'")
        return True, "Email delivered successfully."
    except Exception as e:
        logger.error(f"[EmailService] Delivery failed to '{to_email}': {e}")
        return False, str(e)


def get_delivered_emails():
    """Retrieve all delivered emails in test environment, checking disk inbox if available."""
    with _smtp_lock:
        if os.path.exists(INBOX_FILE):
            try:
                with open(INBOX_FILE, 'r', encoding='utf-8') as f:
                    disk_emails = json.load(f)
                    if disk_emails:
                        return disk_emails
            except Exception:
                pass
        return list(DELIVERED_EMAILS)


def clear_delivered_emails():
    """Clear test inbox in memory and on disk."""
    with _smtp_lock:
        DELIVERED_EMAILS.clear()
        if os.path.exists(INBOX_FILE):
            try:
                with open(INBOX_FILE, 'w', encoding='utf-8') as f:
                    json.dump([], f)
            except Exception:
                pass
