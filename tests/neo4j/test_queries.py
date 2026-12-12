
import pytest

from src.neo4j import queries


def test_count_nodes(monkeypatch):
    expected = [{"type_noeud": ["IP"], "nombre": 10}]

    def fake_execute_read(query, **parameters):
        assert "MATCH (n)" in query
        return expected

    monkeypatch.setattr(queries, "_execute_read", fake_execute_read)

    assert queries.count_nodes() == expected


def test_count_relationships(monkeypatch):
    expected = [{"type_relation": "ORIGINATES", "nombre": 10}]

    def fake_execute_read(query, **parameters):
        assert "MATCH ()-[r]->()" in query
        return expected

    monkeypatch.setattr(queries, "_execute_read", fake_execute_read)

    assert queries.count_relationships() == expected


def test_get_communication_statistics(monkeypatch):
    expected = {
        "total_communications": 100,
        "protocoles": 2,
        "labels": 2,
        "labels_detailles": 1,
    }

    monkeypatch.setattr(
        queries,
        "_execute_read",
        lambda query, **parameters: [expected],
    )

    assert queries.get_communication_statistics() == expected


@pytest.mark.parametrize(
    "function_name",
    ["get_top_source_ips", "get_top_destination_ips"],
)
def test_top_ips_use_limit_parameter(monkeypatch, function_name):
    captured = {}

    def fake_execute_read(query, **parameters):
        captured.update(parameters)
        return []

    monkeypatch.setattr(queries, "_execute_read", fake_execute_read)

    function = getattr(queries, function_name)
    function(limit=5)

    assert captured["limit"] == 5


@pytest.mark.parametrize(
    "function_name",
    ["get_top_source_ips", "get_top_destination_ips"],
)
@pytest.mark.parametrize("invalid_limit", [0, -1, 1.5, "10", True, None])
def test_top_ips_reject_invalid_limits(function_name, invalid_limit):
    function = getattr(queries, function_name)

    with pytest.raises(ValueError):
        function(limit=invalid_limit)


@pytest.mark.parametrize(
    "function_name",
    [
        "get_protocol_distribution",
        "get_label_distribution",
        "get_detailed_label_distribution",
    ],
)
def test_distribution_functions(monkeypatch, function_name):
    expected = [{"nombre": 10}]

    monkeypatch.setattr(
        queries,
        "_execute_read",
        lambda query, **parameters: expected,
    )

    function = getattr(queries, function_name)

    assert function() == expected
