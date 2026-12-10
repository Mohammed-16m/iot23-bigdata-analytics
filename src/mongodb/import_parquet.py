
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq

from pymongo import ReplaceOne
from connection import get_database

DATA_DIR = Path("data/cleaned")
COLLECTION_NAME = "network_flows"
BATCH_SIZE = 5000

# Renommer les colonnes pour faciliter les requêtes MongoDB
COLUMN_MAPPING = {
    "ts": "timestamp",
    "id.orig_h": "orig_ip",
    "id.orig_p": "orig_port",
    "id.resp_h": "resp_ip",
    "id.resp_p": "resp_port",
    "detailed-label": "detailed_label"
}


def clean_value(value):
    """Convertir les valeurs Pandas en valeurs compatibles avec MongoDB."""
    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def import_parquet_file(file_path, collection):
    parquet_file = pq.ParquetFile(file_path)
    total = 0

    for batch in parquet_file.iter_batches(batch_size=BATCH_SIZE):
        df = batch.to_pandas()
        df = df.rename(columns=COLUMN_MAPPING)

        operations = []

        for record in df.to_dict("records"):
            document = {
                key: clean_value(value)
                for key, value in record.items()
            }

            # Identifiant stable pour éviter les doublons
            scenario = document.get("scenario", "unknown")
            uid = document.get("uid")

            if uid is not None:
                document["_id"] = f"{scenario}:{uid}"
            else:
                document["_id"] = f"{file_path.stem}:{total}"

            operations.append(
                ReplaceOne(
                    {"_id": document["_id"]},
                    document,
                    upsert=True
                )
            )

        if operations:
            collection.bulk_write(operations, ordered=False)
            total += len(operations)

    print(f"{file_path.name} : {total} documents traités")
    return total


def main():
    db = get_database()

    if db is None:
        return

    collection = db[COLLECTION_NAME]
    parquet_files = sorted(DATA_DIR.glob("*.parquet"))

    if not parquet_files:
        print(f"Aucun fichier Parquet trouvé dans {DATA_DIR}")
        return

    total = 0

    for file_path in parquet_files:
        total += import_parquet_file(file_path, collection)

    print(f"Import terminé : {total} documents traités.")
    print(f"Total dans MongoDB : {collection.count_documents({})}")


if __name__ == "__main__":
    main()
