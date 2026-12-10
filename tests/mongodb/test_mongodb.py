
import unittest
from unittest.mock import MagicMock

from src.mongodb.queries import (
    total_flows,
    count_by_label,
    count_by_protocol,
    top_source_ips,
    count_by_scenario,
    count_by_connection_state
)


class TestMongoDBQueries(unittest.TestCase):

    def setUp(self):
        self.collection = MagicMock()

    def test_total_flows(self):
        self.collection.count_documents.return_value = 100
        result = total_flows(self.collection)
        self.assertEqual(result, 100)

    def test_count_by_label(self):
        expected = [{"_id": "Benign", "total": 60}]
        self.collection.aggregate.return_value = expected

        result = count_by_label(self.collection)
        self.assertEqual(result, expected)

    def test_count_by_protocol(self):
        expected = [{"_id": "tcp", "total": 50}]
        self.collection.aggregate.return_value = expected

        result = count_by_protocol(self.collection)
        self.assertEqual(result, expected)

    def test_top_source_ips(self):
        expected = [{"_id": "192.168.1.1", "total": 20}]
        self.collection.aggregate.return_value = expected

        result = top_source_ips(self.collection)
        self.assertEqual(result, expected)

    def test_count_by_scenario(self):
        expected = [{"_id": "Scenario-1", "total": 30}]
        self.collection.aggregate.return_value = expected

        result = count_by_scenario(self.collection)
        self.assertEqual(result, expected)

    def test_count_by_connection_state(self):
        expected = [{"_id": "SF", "total": 40}]
        self.collection.aggregate.return_value = expected

        result = count_by_connection_state(self.collection)
        self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()
