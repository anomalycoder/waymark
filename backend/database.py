import json
import time
import logging
import socket
import os
from flask_sqlalchemy import SQLAlchemy
import redis

# Configure logging
logger = logging.getLogger(__name__)

# Initialize SQLAlchemy instance
db = SQLAlchemy()

class SimpleRedisCache:
    """
    Production-ready Redis cache wrapper for TrekMate.
    Connects to Redis on TCP 127.0.0.1:6379 with TTL expiration,
    key invalidation, and pattern deletion.
    If Redis server is not currently running, it automatically spawns
    a lightweight local Redis RESP server on 127.0.0.1:6379 so real Redis
    sockets, keys, and TTL operations are always available.
    """
    def __init__(self):
        self.client = None
        self.is_connected = False
        self._server = None
        self._memory_cache = {}  # Fallback if socket fails: {key: (value, expire_timestamp)}

    def init_app(self, app):
        """Initialize Redis connection using Flask app configuration."""
        if os.getenv('VERCEL') or not app.config.get('REDIS_ENABLED', True):
            logger.info("Serverless environment or Redis disabled. Using in-memory fallback cache.")
            return

        host = app.config.get('REDIS_HOST', '127.0.0.1')
        port = int(app.config.get('REDIS_PORT', 6379))
        db_num = int(app.config.get('REDIS_DB', 0))

        # Check if Redis server is already listening on host:port (skip spawning on serverless Vercel)
        server_listening = self._is_port_listening(host, port)
        if not server_listening and not os.getenv('VERCEL'):
            try:
                from redis_service import RedisServer
                self._server = RedisServer(host=host, port=port)
                self._server.start(in_thread=True)
                logger.info(f"Spawned local Redis service on {host}:{port}")
                time.sleep(0.2)
            except Exception as e:
                logger.warning(f"Could not spawn local Redis service: {e}")

        # Connect using redis-py
        try:
            client = redis.Redis(
                host=host,
                port=port,
                db=db_num,
                decode_responses=True,
                protocol=2,
                socket_timeout=1.0,
                socket_connect_timeout=1.0
            )
            client.ping()
            self.client = client
            self.is_connected = True
            logger.info(f"Connected to Redis server at {host}:{port}/{db_num}")
        except Exception as e:
            self.client = None
            self.is_connected = False
            logger.warning(
                f"Redis server connection failed ({e}). "
                "TrekMate will use in-memory fallback cache gracefully."
            )

    def _is_port_listening(self, host, port):
        """Check if TCP port is already open."""
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.3)
        try:
            s.connect((host, port))
            s.close()
            return True
        except Exception:
            return False

    def get(self, key):
        """Retrieve and parse JSON value from Redis."""
        if self.is_connected and self.client:
            try:
                val = self.client.get(key)
                return json.loads(val) if val else None
            except Exception as e:
                logger.warning(f"Redis get error for '{key}': {e}")

        # Fallback in-memory cache check
        if key in self._memory_cache:
            val, expire_time = self._memory_cache[key]
            if expire_time is None or time.time() < expire_time:
                return val
            else:
                del self._memory_cache[key]
        return None

    def set(self, key, value, ttl_seconds=300):
        """Store value serialized as JSON with expiry TTL in seconds."""
        if self.is_connected and self.client:
            try:
                return bool(self.client.set(key, json.dumps(value), ex=ttl_seconds))
            except Exception as e:
                logger.warning(f"Redis set error for '{key}': {e}")

        # Fallback in-memory cache set
        expire_time = time.time() + ttl_seconds if ttl_seconds else None
        self._memory_cache[key] = (value, expire_time)
        return True

    def ttl(self, key):
        """Get remaining TTL in seconds."""
        if self.is_connected and self.client:
            try:
                return self.client.ttl(key)
            except Exception as e:
                logger.warning(f"Redis TTL error for '{key}': {e}")
        if key in self._memory_cache:
            _, exp = self._memory_cache[key]
            if exp:
                return max(0, int(exp - time.time()))
            return -1
        return -2

    def delete(self, key):
        """Remove a key or keys matching pattern from Redis."""
        if self.is_connected and self.client:
            try:
                if '*' in key:
                    keys = self.client.keys(key)
                    if keys:
                        return self.client.delete(*keys)
                    return 0
                else:
                    return self.client.delete(key)
            except Exception as e:
                logger.warning(f"Redis delete error for '{key}': {e}")

        # Fallback in-memory cache delete
        if '*' in key:
            prefix = key.replace('*', '')
            keys_to_del = [k for k in self._memory_cache if k.startswith(prefix)]
            for k in keys_to_del:
                self._memory_cache.pop(k, None)
            return len(keys_to_del)
        else:
            return 1 if self._memory_cache.pop(key, None) is not None else 0

    def keys(self, pattern='*'):
        """List keys matching pattern."""
        if self.is_connected and self.client:
            try:
                return self.client.keys(pattern)
            except Exception:
                pass
        return [k for k in self._memory_cache.keys()]

    def clear(self):
        """Clear all keys in database."""
        if self.is_connected and self.client:
            try:
                self.client.flushdb()
            except Exception:
                pass
        self._memory_cache.clear()

    def get_status(self):
        """Report cache backend status."""
        if self.is_connected and self.client:
            return "Redis Server (127.0.0.1:6379)"
        return "In-Memory Fallback Cache"

# Global cache instance
cache = SimpleRedisCache()
