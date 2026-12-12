
from src.redis.connection import get_redis_connection


def increment_protocol_count(protocol, count=1, client=None):
    """Increment the number of connections for a protocol."""
    r = client if client is not None else get_redis_connection()
    if protocol:
        r.hincrby("iot23:protocol_counts", protocol, count)


def increment_label_count(label, count=1, client=None):
    """Increment the number of connections for a label."""
    r = client if client is not None else get_redis_connection()
    if label:
        r.hincrby("iot23:label_counts", label, count)


def increment_total_connections(count=1, client=None):
    """Increment the total number of connections."""
    r = client if client is not None else get_redis_connection()
    r.incrby("iot23:total_connections", count)


def update_batch_statistics(client, stats):
    """Update Redis statistics using one pipeline."""

    pipe = client.pipeline(transaction=False)

    pipe.incrby(
        "iot23:total_connections",
        stats["total_connections"]
    )

    pipe.incrby(
        "iot23:total_bytes",
        stats["total_bytes"]
    )

    for protocol, count in stats["protocol_counts"].items():
        pipe.hincrby("iot23:protocol_counts", protocol, count)

    for label, count in stats["label_counts"].items():
        pipe.hincrby("iot23:label_counts", label, count)

    for scenario, count in stats["scenario_counts"].items():
        pipe.hincrby("iot23:scenario_counts", scenario, count)

    for state, count in stats["state_counts"].items():
        pipe.hincrby("iot23:state_counts", state, count)

    for hour, count in stats["hourly_counts"].items():
        pipe.hincrby("iot23:hourly_counts", hour, count)

    pipe.execute()
