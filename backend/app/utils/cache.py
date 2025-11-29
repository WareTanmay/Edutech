import redis
import json
import logging
from flask import current_app

class Cache:
    def __init__(self, app=None):
        self.redis_client = None
        if app:
            self.init_app(app)
            
    def init_app(self, app):
        try:
            self.redis_client = redis.from_url(app.config['REDIS_URL'])
            self.redis_client.ping()
            logging.info("Connected to Redis")
        except Exception as e:
            logging.warning(f"Redis connection failed: {e}. Using in-memory fallback.")
            self.redis_client = None
            self._local_cache = {}

    def get(self, key):
        if self.redis_client:
            try:
                val = self.redis_client.get(key)
                return json.loads(val) if val else None
            except:
                return None
        else:
            return self._local_cache.get(key)

    def set(self, key, value, timeout=3600):
        if self.redis_client:
            try:
                self.redis_client.setex(key, timeout, json.dumps(value))
            except:
                pass
        else:
            self._local_cache[key] = value

cache = Cache()
