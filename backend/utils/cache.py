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


_local_idempotency_keys = set()


def acquire_idempotency_key(key, ttl=86400):
    """Atomically acquire an idempotency key; returns True if newly acquired, False if already sent."""
    if redis_client is not None:
        try:
            return bool(redis_client.set(key, '1', nx=True, ex=ttl))
        except Exception:
            pass
    if key in _local_idempotency_keys:
        return False
    _local_idempotency_keys.add(key)
    return True


def reset_local_idempotency_keys():
    """Clear in-memory idempotency keys (used in tests)."""
    _local_idempotency_keys.clear()
