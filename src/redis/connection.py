
import redis


def get_redis_connection():
    """Create and return a Redis connection."""
    client = redis.Redis(
        host="localhost",
        port=6379,
        db=0,
        decode_responses=True
    )

    # Verify connection
    client.ping()

    return client
