
import pytest

from src.neo4j.importer import (
    DATA_COLUMNS,
    REQUIRED_COLUMNS,
    make_key,
    clean_value,
    validate_row,
    prepare_records,
    import_parquet,
)


@pytest.fixture
def valid_row():
    """Créer une communication représentative du schéma IoT-23."""

    return {
        "ts": 1234567890.0,
        "uid": "C123456789",
        "id.orig_h": "192.168.1.10",
        "id.orig_p": 54321,
        "id.resp_h": "192.168.1.1",
        "id.resp_p": 80,
        "proto": "tcp",
        "service": "http",
        "duration": 1.5,
        "orig_bytes": 100,
        "resp_bytes": 200,
        "conn_state": "SF",
        "local_orig": True,
        "local_resp": True,
        "missed_bytes": 0,
        "history": "ShADadf",
        "orig_pkts": 2,
        "orig_ip_bytes": 180,
        "resp_pkts": 3,
        "resp_ip_bytes": 280,
        "tunnel_parents": None,
        "label": "Benign",
        "detailed-label": None,
        "scenario": "CTU-IoT-20",
        "source_file": "capture-20-1",
    }


def test_make_key_is_deterministic():
    """Une même entrée doit toujours produire la même clé."""

    assert make_key("scenario|capture|uid") == make_key(
        "scenario|capture|uid"
    )


def test_make_key_is_sha256():
    """La clé générée doit avoir une longueur SHA-256."""

    assert len(make_key("test")) == 64


def test_clean_value_preserves_none():
    """Les valeurs nulles doivent rester None."""

    assert clean_value(None) is None


def test_validate_row_accepts_valid_data(valid_row):
    """Une communication complète doit être acceptée."""

    validate_row(valid_row, 1)


@pytest.mark.parametrize("column", REQUIRED_COLUMNS)
def test_validate_row_rejects_missing_required_values(
    valid_row,
    column,
):
    """Un champ obligatoire manquant doit provoquer une erreur."""

    valid_row[column] = None

    with pytest.raises(ValueError):
        validate_row(valid_row, 1)


@pytest.mark.parametrize("column", REQUIRED_COLUMNS)
def test_validate_row_rejects_empty_required_strings(
    valid_row,
    column,
):
    """Un champ obligatoire vide doit être refusé."""

    valid_row[column] = "   "

    with pytest.raises(ValueError):
        validate_row(valid_row, 1)


def test_prepare_records_preserves_null_values(valid_row):
    """Les valeurs nulles du schéma doivent être conservées."""

    records = prepare_records([valid_row])

    assert len(records) == 1
    assert records[0]["properties"]["tunnel_parents"] is None
    assert records[0]["properties"]["detailed-label"] is None


def test_prepare_records_creates_deterministic_keys(valid_row):
    """Les clés doivent être déterministes pour une même communication."""

    first = prepare_records([valid_row])[0]
    second = prepare_records([valid_row])[0]

    assert first["capture_key"] == second["capture_key"]
    assert first["flow_key"] == second["flow_key"]


def test_prepare_records_keeps_all_source_columns(valid_row):
    """Toutes les colonnes originales doivent être présentes."""

    records = prepare_records([valid_row])

    assert set(records[0]["properties"].keys()) == set(DATA_COLUMNS)


def test_prepare_records_uses_ip_addresses(valid_row):
    """Les adresses IP doivent être correctement extraites."""

    records = prepare_records([valid_row])

    assert records[0]["source_ip"] == "192.168.1.10"
    assert records[0]["target_ip"] == "192.168.1.1"


@pytest.mark.parametrize(
    "invalid_batch_size",
    [0, -1, 1.5, "500", True, False, None],
)
def test_import_parquet_rejects_invalid_batch_size(
    invalid_batch_size,
    tmp_path,
):
    """Un batch_size invalide doit provoquer une ValueError."""

    parquet_path = tmp_path / "test.parquet"
    parquet_path.touch()

    with pytest.raises(ValueError, match="batch_size"):
        import_parquet(
            parquet_path,
            batch_size=invalid_batch_size,
        )
