
from pathlib import Path
import shutil
import pandas as pd
import pyarrow.parquet as pq

from pymongo import ReplaceOne
from connection import get_database

# Dossier contenant les 23 scénarios Parquet
DATA_DIR = Path(
    r"C:\Users\-\Desktop\IoT23-BigData\data\cleaned\iot23_groupe1"
)

COLLECTION_NAME = "network_flows"
BATCH_SIZE = 5000

# Arrêt de sécurité : conserver au moins 20 Go libres
MIN_FREE_GB = 20

COLUMN_MAPPING = {
    "ts": "timestamp",
    "id.orig_h": "orig_ip",
    "id.orig_p": "orig_port",
    "id.resp_h": "resp_ip",
    "id.resp_p": "resp_port",
    "detailed-label": "detailed_label"
}


def clean_value(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def check_disk_space():
    free_gb = shutil.disk_usage("C:\\").free / (1024 ** 3)
    print(f"Espace libre sur C: {free_gb:.2f} Go")

    if free_gb < MIN_FREE_GB:
        raise RuntimeError(
            "Arrêt de sécurité : moins de 20 Go disponibles."
        )


def import_parquet_file(file_path, collection):
    parquet_file = pq.ParquetFile(file_path)
    total = 0

    print(f"\nDébut : {file_path.name}")

    for batch in parquet_file.iter_batches(batch_size=BATCH_SIZE):
        check_disk_space()

        df = batch.to_pandas().rename(columns=COLUMN_MAPPING)
        operations = []

        for record in df.to_dict("records"):
            document = {
                key: clean_value(value)
                for key, value in record.items()
            }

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

        print(f"{file_path.name} : {total:,} documents traités")

    print(f"Terminé : {file_path.name} ({total:,} documents)")
    return total


def main():
    db = get_database()
    if db is None:
        return

    collection = db[COLLECTION_NAME]

    # Exclure Somfy-01.parquet : doublon du scénario 7-1
    parquet_files = sorted(
        file for file in DATA_DIR.glob("*.parquet")
        if file.name != "Somfy-01.parquet"
    )

    if len(parquet_files) != 23:
        print(f"Attention : {len(parquet_files)} fichiers trouvés au lieu de 23.")
        return

    print(f"Nombre de scénarios : {len(parquet_files)}")
    print(f"Documents déjà présents : {collection.count_documents({})}")

    total = 0

    try:
        for index, file_path in enumerate(parquet_files, start=1):
            print(f"\n===== SCÉNARIO {index}/23 =====")
            total += import_parquet_file(file_path, collection)

    except Exception as error:
        print(f"\nIMPORTATION INTERROMPUE : {error}")

    finally:
        print("\n===== BILAN =====")
        print(f"Documents traités pendant cette exécution : {total:,}")
        print(f"Total dans MongoDB : {collection.count_documents({}):,}")
        print(
            f"Espace libre : "
            f"{shutil.disk_usage('C:\\').free / (1024 ** 3):.2f} Go"
        )


if __name__ == "__main__":
    main()
