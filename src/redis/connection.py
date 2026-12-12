
import redis


def get_redis_connection(db=0):
    """Create and return a Redis connection."""
    client = redis.Redis(
        host="localhost",
        port=6379,
        db=db,
        decode_responses=True
    )

    client.ping()
    return client
