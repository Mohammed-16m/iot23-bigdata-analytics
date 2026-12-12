
from pathlib import Path
from collections import Counter
import time

import pyarrow.parquet as pq
import pandas as pd

from src.redis.connection import get_redis_connection
from src.redis.operations import update_batch_statistics


# Dataset location
DATA_DIR = Path(
    r"C:\Users\-\Desktop\IoT23-BigData\data\cleaned\iot23_groupe1"
)

BATCH_SIZE = 5000

COLUMNS = [
    "ts",
    "proto",
    "orig_bytes",
    "resp_bytes",
    "conn_state",
    "label",
    "scenario",
]

# Redis keys
PROCESSED_FILES_KEY = "iot23:processed_files"


def calculate_statistics(df):
    """Calculate statistics for one batch."""

    total_bytes = (
        pd.to_numeric(df["orig_bytes"], errors="coerce").fillna(0).sum()
        + pd.to_numeric(df["resp_bytes"], errors="coerce").fillna(0).sum()
    )

    timestamps = pd.to_numeric(df["ts"], errors="coerce")

    hours = (
        pd.to_datetime(timestamps, unit="s", errors="coerce")
        .dropna()
        .dt.strftime("%Y-%m-%d %H:00")
    )

    return {
        "total_connections": len(df),
        "total_bytes": int(total_bytes),
        "protocol_counts": Counter(df["proto"].dropna().astype(str)),
        "label_counts": Counter(df["label"].dropna().astype(str)),
        "scenario_counts": Counter(df["scenario"].dropna().astype(str)),
        "state_counts": Counter(df["conn_state"].dropna().astype(str)),
        "hourly_counts": Counter(hours),
    }


def process_file(file_path, client):
    """Read and process a Parquet file in batches."""

    print(f"\nProcessing: {file_path.name}")

    parquet_file = pq.ParquetFile(file_path)

    rows_processed = 0

    for batch in parquet_file.iter_batches(
        batch_size=BATCH_SIZE,
        columns=COLUMNS
    ):
        df = batch.to_pandas()

        stats = calculate_statistics(df)

        update_batch_statistics(client, stats)

        rows_processed += len(df)

        if rows_processed % 50000 < BATCH_SIZE:
            print(f"Rows processed: {rows_processed:,}")

    print(f"Completed: {file_path.name}")
    print(f"Total rows: {rows_processed:,}")

    return rows_processed


def main():
    if not DATA_DIR.exists():
        raise FileNotFoundError(
            f"Dataset folder not found: {DATA_DIR}"
        )

    files = sorted(DATA_DIR.glob("*.parquet"))

    # Exclude duplicate file
    files = [
        file for file in files
        if file.name != "Somfy-01.parquet"
    ]

    if len(files) != 23:
        raise ValueError(
            f"Expected 23 files, found {len(files)}"
        )

    client = get_redis_connection(db=2)

    start_time = time.time()
    total_rows = 0
    processed_count = 0

    try:
        for file_path in files:

            # Skip files already processed
            if client.sismember(PROCESSED_FILES_KEY, file_path.name):
                print(f"\nSkipping already processed file: {file_path.name}")
                continue

            rows = process_file(file_path, client)

            total_rows += rows

            # Mark file as processed only after completion
            client.sadd(PROCESSED_FILES_KEY, file_path.name)

            processed_count += 1

        print(
            f"\nSuccessfully processed {processed_count} new file(s)."
        )

    finally:
        client.close()

    elapsed_time = time.time() - start_time

    print("\n========== RESULTS ==========")
    print(f"Total files detected: {len(files)}")
    print(f"New files processed: {processed_count}")
    print(f"Rows processed during this execution: {total_rows:,}")
    print(f"Execution time: {elapsed_time:.2f} seconds")


if __name__ == "__main__":
    main()
