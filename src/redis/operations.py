
from src.redis.connection import get_redis_connection


def increment_protocol_count(protocol):
    """Increment the number of connections for a protocol."""
    r = get_redis_connection()
    r.hincrby("iot23:protocol_counts", protocol, 1)


def increment_label_count(label):
    """Increment the number of connections for a label."""
    r = get_redis_connection()
    r.hincrby("iot23:label_counts", label, 1)


def increment_total_connections(count=1):
    """Increment the total number of connections."""
    r = get_redis_connection()
    r.incrby("iot23:total_connections", count)
