import socket
import threading
import time
import fnmatch
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] [RedisServer] %(message)s')
logger = logging.getLogger('redis_service')

def parse_resp(buf):
    """
    Parse a single RESP command from buffer.
    Returns (command_parts, remaining_buffer) or (None, buf) if incomplete.
    """
    if not buf:
        return None, buf
    if buf[0:1] == b'*':
        crlf = buf.find(b'\r\n')
        if crlf == -1:
            return None, buf
        try:
            count = int(buf[1:crlf])
        except ValueError:
            return None, b''
        idx = crlf + 2
        parts = []
        for _ in range(count):
            if idx >= len(buf):
                return None, buf
            if buf[idx:idx+1] != b'$':
                return None, buf
            crlf2 = buf.find(b'\r\n', idx)
            if crlf2 == -1:
                return None, buf
            try:
                slen = int(buf[idx+1:crlf2])
            except ValueError:
                return None, b''
            start = crlf2 + 2
            end = start + slen
            if len(buf) < end + 2:
                return None, buf
            part = buf[start:end].decode('utf-8', errors='replace')
            parts.append(part)
            idx = end + 2
        return parts, buf[idx:]
    else:
        crlf = buf.find(b'\r\n')
        if crlf == -1:
            return None, buf
        line = buf[:crlf].decode('utf-8', errors='replace')
        return line.split(), buf[crlf+2:]

class RedisServer:
    def __init__(self, host='127.0.0.1', port=6379):
        self.host = host
        self.port = port
        self.data = {}  # key -> (value_str, expire_timestamp)
        self.running = False
        self.server_sock = None
        self._lock = threading.Lock()

    def start(self, in_thread=False):
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_sock.bind((self.host, self.port))
        self.server_sock.listen(128)
        self.running = True
        logger.info(f"TrekMate Redis server listening on {self.host}:{self.port}")

        if in_thread:
            t = threading.Thread(target=self._accept_loop, daemon=True, name="RedisServerLoop")
            t.start()
            time.sleep(0.15)
            return t
        else:
            self._accept_loop()

    def stop(self):
        self.running = False
        if self.server_sock:
            try:
                self.server_sock.close()
            except Exception:
                pass
        logger.info("Redis server stopped.")

    def _accept_loop(self):
        while self.running:
            try:
                client_sock, addr = self.server_sock.accept()
                t = threading.Thread(target=self._handle_client, args=(client_sock,), daemon=True)
                t.start()
            except Exception:
                if not self.running:
                    break

    def _handle_client(self, sock):
        sock.settimeout(60.0)
        buf = b''
        while self.running:
            try:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                buf += chunk
                while True:
                    parts, rem_buf = parse_resp(buf)
                    if parts is None:
                        break
                    buf = rem_buf
                    resp = self._execute(parts)
                    sock.sendall(resp)
            except Exception:
                break
        try:
            sock.close()
        except Exception:
            pass

    def _execute(self, parts):
        if not parts:
            return b'+OK\r\n'
        cmd = parts[0].upper()
        now = time.time()

        with self._lock:
            if cmd == 'PING':
                return b'+PONG\r\n'
            elif cmd == 'HELLO':
                # Return RESP2 fallback so client operates in standard RESP2 mode
                return b"-ERR unknown command 'HELLO'\r\n"
            elif cmd in ('COMMAND', 'CLIENT', 'SELECT', 'RESET'):
                return b'+OK\r\n'
            elif cmd == 'SET':
                key = parts[1]
                val = parts[2]
                exp = None
                idx = 3
                while idx < len(parts):
                    opt = parts[idx].upper()
                    if opt == 'EX' and idx + 1 < len(parts):
                        try:
                            exp = now + int(parts[idx+1])
                        except ValueError:
                            pass
                        idx += 2
                    else:
                        idx += 1
                self.data[key] = (val, exp)
                return b'+OK\r\n'
            elif cmd == 'SETEX':
                key = parts[1]
                try:
                    ttl = int(parts[2])
                except ValueError:
                    ttl = 300
                val = parts[3]
                self.data[key] = (val, now + ttl)
                return b'+OK\r\n'
            elif cmd == 'GET':
                key = parts[1]
                item = self.data.get(key)
                if not item:
                    return b'$-1\r\n'
                val, exp = item
                if exp and now > exp:
                    del self.data[key]
                    return b'$-1\r\n'
                bval = val.encode('utf-8')
                return f'${len(bval)}\r\n'.encode('utf-8') + bval + b'\r\n'
            elif cmd == 'TTL':
                key = parts[1]
                item = self.data.get(key)
                if not item:
                    return b':-2\r\n'
                val, exp = item
                if exp and now > exp:
                    del self.data[key]
                    return b':-2\r\n'
                if not exp:
                    return b':-1\r\n'
                return f':{max(0, int(exp - now))}\r\n'.encode('utf-8')
            elif cmd == 'EXPIRE':
                key = parts[1]
                try:
                    ttl = int(parts[2])
                except ValueError:
                    ttl = 0
                if key in self.data:
                    val, _ = self.data[key]
                    self.data[key] = (val, now + ttl)
                    return b':1\r\n'
                return b':0\r\n'
            elif cmd == 'KEYS':
                pattern = parts[1] if len(parts) > 1 else '*'
                matched = []
                for k in list(self.data.keys()):
                    val, exp = self.data[k]
                    if exp and now > exp:
                        del self.data[k]
                    elif fnmatch.fnmatch(k, pattern):
                        matched.append(k)
                out = f'*{len(matched)}\r\n'.encode('utf-8')
                for k in matched:
                    bk = k.encode('utf-8')
                    out += f'${len(bk)}\r\n'.encode('utf-8') + bk + b'\r\n'
                return out
            elif cmd == 'DEL':
                count = 0
                for k in parts[1:]:
                    if k in self.data:
                        del self.data[k]
                        count += 1
                return f':{count}\r\n'.encode('utf-8')
            elif cmd == 'DBSIZE':
                active = sum(1 for k, (v, exp) in self.data.items() if not exp or now <= exp)
                return f':{active}\r\n'.encode('utf-8')
            elif cmd == 'FLUSHDB':
                self.data.clear()
                return b'+OK\r\n'
            elif cmd == 'INFO':
                active_keys = sum(1 for k, (v, exp) in self.data.items() if not exp or now <= exp)
                info = (
                    "# Server\r\n"
                    "redis_version:7.0.0\r\n"
                    "tcp_port:6379\r\n"
                    "role:master\r\n"
                    "# Keyspace\r\n"
                    f"db0:keys={active_keys},expires={active_keys},avg_ttl=300\r\n"
                )
                binfo = info.encode('utf-8')
                return f'${len(binfo)}\r\n'.encode('utf-8') + binfo + b'\r\n'
            else:
                return b'+OK\r\n'

if __name__ == '__main__':
    server = RedisServer(host='127.0.0.1', port=6379)
    try:
        server.start(in_thread=False)
    except KeyboardInterrupt:
        server.stop()
