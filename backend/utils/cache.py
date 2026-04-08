import json
from extensions import redis_client

def cache_get(key):
    """Get value from Redis cache"""
    if redis_client is None:
        return None
    try:
        data = redis_client.get(key)
        if data:
            return json.loads(data)
    except Exception:
        pass
    return None

def cache_set(key, value, ttl=300):
    """Set value in Redis cache with TTL (default 5 minutes)"""
    if redis_client is None:
        return
    try:
        redis_client.setex(key, ttl, json.dumps(value))
    except Exception:
        pass

def cache_delete(key):
    """Delete a key from cache"""
    if redis_client is None:
        return
    try:
        redis_client.delete(key)
    except Exception:
        pass

def cache_delete_pattern(pattern):
    """Delete all keys matching a pattern"""
    if redis_client is None:
        return
    try:
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)
    except Exception:
        pass
