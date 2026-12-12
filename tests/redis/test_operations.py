
import unittest
from unittest.mock import patch
import redis

from src.redis import operations


class TestRedisOperations(unittest.TestCase):

    def setUp(self):
        # Base Redis de test : DB 1
        self.client = redis.Redis(
            host="localhost",
            port=6379,
            db=1,
            decode_responses=True
        )

        self.client.flushdb()

        self.connection_patch = patch.object(
            operations,
            "get_redis_connection",
            return_value=self.client
        )
        self.connection_patch.start()

    def tearDown(self):
        self.client.flushdb()
        self.connection_patch.stop()
        self.client.close()

    def test_increment_protocol_count(self):
        operations.increment_protocol_count("tcp")

        result = self.client.hget(
            "iot23:protocol_counts", "tcp"
        )

        self.assertEqual(result, "1")

    def test_increment_label_count(self):
        operations.increment_label_count("Benign")

        result = self.client.hget(
            "iot23:label_counts", "Benign"
        )

        self.assertEqual(result, "1")

    def test_increment_total_connections(self):
        operations.increment_total_connections(10)

        result = self.client.get(
            "iot23:total_connections"
        )

        self.assertEqual(result, "10")


if __name__ == "__main__":
    unittest.main()
