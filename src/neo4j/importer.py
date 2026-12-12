
import hashlib
from pathlib import Path

import pyarrow.parquet as pq

from src.neo4j.connection import create_driver


# Schéma commun des fichiers Parquet : 25 colonnes.
DATA_COLUMNS = [
    "ts",
    "uid",
    "id.orig_h",
    "id.orig_p",
    "id.resp_h",
    "id.resp_p",
    "proto",
    "service",
    "duration",
    "orig_bytes",
    "resp_bytes",
    "conn_state",
    "local_orig",
    "local_resp",
    "missed_bytes",
    "history",
    "orig_pkts",
    "orig_ip_bytes",
    "resp_pkts",
    "resp_ip_bytes",
    "tunnel_parents",
    "label",
    "detailed-label",
    "scenario",
    "source_file",
]

# Champs obligatoires pour identifier une communication.
REQUIRED_COLUMNS = [
    "uid",
    "id.orig_h",
    "id.resp_h",
    "scenario",
    "source_file",
]


# Création des nœuds et des relations.
IMPORT_QUERY = """
UNWIND $rows AS row

MERGE (source:IP {
    address: row.source_ip,
    capture_key: row.capture_key
})

MERGE (target:IP {
    address: row.target_ip,
    capture_key: row.capture_key
})

MERGE (communication:Communication {
    flow_key: row.flow_key
})

SET communication += row.properties
SET communication.capture_key = row.capture_key

MERGE (source)-[:ORIGINATES]->(communication)
MERGE (communication)-[:TARGETS]->(target)
"""


def make_key(value):
    """Créer une clé SHA-256 déterministe."""
    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def clean_value(value):
    """Convertir les valeurs Arrow en valeurs Python."""

    if value is None:
        return None

    if hasattr(value, "as_py"):
        value = value.as_py()

    return value


def validate_row(row, row_number):
    """
    Vérifier les champs indispensables d'une communication.
    Les autres colonnes peuvent conserver leurs valeurs nulles.
    """

    for column in REQUIRED_COLUMNS:

        value = clean_value(row.get(column))

        if value is None:
            raise ValueError(
                f"Valeur manquante dans '{column}', "
                f"ligne {row_number}."
            )

        if isinstance(value, str) and not value.strip():
            raise ValueError(
                f"Valeur vide dans '{column}', "
                f"ligne {row_number}."
            )


def prepare_records(rows, start_row=1):
    """Préparer un lot de communications pour Neo4j."""

    records = []

    for index, row in enumerate(rows):

        row_number = start_row + index

        validate_row(row, row_number)

        scenario = str(row["scenario"])
        source_file = str(row["source_file"])
        uid = str(row["uid"])

        # Conserver exactement la formule des clés déjà utilisées.
        capture_key = make_key(
            scenario + "|" + source_file
        )

        flow_key = make_key(
            scenario + "|" + source_file + "|" + uid
        )

        properties = {
            column: clean_value(row[column])
            for column in DATA_COLUMNS
        }

        records.append({
            "capture_key": capture_key,
            "flow_key": flow_key,
            "source_ip": str(row["id.orig_h"]),
            "target_ip": str(row["id.resp_h"]),
            "properties": properties,
        })

    return records


def import_batch(transaction, records):
    """Importer un lot dans une transaction Neo4j."""

    transaction.run(
        IMPORT_QUERY,
        rows=records
    ).consume()


def import_parquet(file_path, batch_size=500):
    """
    Importer un fichier Parquet dans Neo4j par lots.

    Chaque lot est traité dans une transaction indépendante.
    Une erreur interrompt l'importation sans annuler les lots
    précédemment validés.
    """

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Fichier Parquet introuvable : {file_path}"
        )

    if (
        not isinstance(batch_size, int)
        or isinstance(batch_size, bool)
        or batch_size <= 0
    ):
        raise ValueError(
            "batch_size doit être un entier strictement positif."
        )

    parquet_file = pq.ParquetFile(file_path)

    available_columns = set(parquet_file.schema_arrow.names)
    missing_columns = [
        column
        for column in DATA_COLUMNS
        if column not in available_columns
    ]

    if missing_columns:
        raise ValueError(
            "Colonnes manquantes dans le fichier Parquet : "
            + ", ".join(missing_columns)
        )

    driver = create_driver()

    total_imported = 0
    batch_number = 0

    try:
        driver.verify_connectivity()

        with driver.session() as session:

            for batch in parquet_file.iter_batches(
                batch_size=batch_size,
                columns=DATA_COLUMNS,
            ):

                rows = batch.to_pylist()

                records = prepare_records(
                    rows,
                    start_row=total_imported + 1,
                )

                # Une transaction par lot.
                session.execute_write(
                    import_batch,
                    records,
                )

                total_imported += len(records)
                batch_number += 1

                print(
                    f"Lot {batch_number} : "
                    f"{len(records)} communications importées "
                    f"(total : {total_imported})"
                )

        print("\nImportation terminée avec succès.")
        print("Fichier :", file_path.name)
        print("Total importé :", total_imported)

        return total_imported

    finally:
        driver.close()
