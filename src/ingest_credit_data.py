from pathlib import Path
import hashlib

import pandas as pd
import psycopg
from psycopg import sql
from dotenv import dotenv_values

from data_profiling import load_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "default_of_credit_card_clients.xls"
)

CONFIG = dotenv_values(PROJECT_ROOT / ".env")

SOURCE_COLUMNS = [
    "ID", "LIMIT_BAL", "SEX", "EDUCATION",
    "MARRIAGE", "AGE",
    "PAY_0", "PAY_2", "PAY_3",
    "PAY_4", "PAY_5", "PAY_6",
    "BILL_AMT1", "BILL_AMT2", "BILL_AMT3",
    "BILL_AMT4", "BILL_AMT5", "BILL_AMT6",
    "PAY_AMT1", "PAY_AMT2", "PAY_AMT3",
    "PAY_AMT4", "PAY_AMT5", "PAY_AMT6",
    "default payment next month",
]

DB_COLUMNS = [
    "customer_id" if col == "ID"
    else col.lower().replace(" ", "_")
    for col in SOURCE_COLUMNS
]


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_dataset(df):
    if list(df.columns) != SOURCE_COLUMNS:
        raise ValueError("Unexpected source schema.")

    if len(df) != 30000:
        raise ValueError("Unexpected source record count.")

    if df.isna().any().any():
        raise ValueError("Missing values detected.")

    if df["ID"].duplicated().any():
        raise ValueError("Duplicate customer IDs detected.")

    if not all(
        pd.api.types.is_integer_dtype(dtype)
        for dtype in df.dtypes
    ):
        raise ValueError("Unexpected data types.")

    if not df["default payment next month"].isin([0, 1]).all():
        raise ValueError("Invalid default labels.")

    payment_columns = [
        col for col in SOURCE_COLUMNS
        if col.startswith("PAY_AMT")
    ]

    if (df[payment_columns] < 0).any().any():
        raise ValueError("Negative payment amounts detected.")

    print("PASS: Source data validation.")


def main():
    print("=== CREDIT REPORTING DATA INGESTION ===")

    source_hash = checksum(DATA_PATH)
    df = load_dataset(DATA_PATH)

    if checksum(DATA_PATH) != source_hash:
        raise ValueError("Source file changed during extraction.")

    validate_dataset(df)

    with psycopg.connect(
        host="127.0.0.1",
        port=55432,
        dbname=CONFIG["POSTGRES_DB"],
        user=CONFIG["POSTGRES_USER"],
        password=CONFIG["POSTGRES_PASSWORD"],
        connect_timeout=10,
    ) as conn:

        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO audit.ingestion_batches (
                    source_sha256,
                    source_filename,
                    source_record_count
                )
                VALUES (%s, %s, %s)
                ON CONFLICT (source_sha256) DO NOTHING
                RETURNING source_sha256
                """,
                (source_hash, DATA_PATH.name, len(df))
            )

            new_batch = cur.fetchone() is not None

            if new_batch:
                copy_query = sql.SQL(
                    "COPY raw.credit_card_clients ({}) FROM STDIN"
                ).format(
                    sql.SQL(", ").join(
                        map(
                            sql.Identifier,
                            ["source_sha256", *DB_COLUMNS]
                        )
                    )
                )

                with cur.copy(copy_query) as copy:
                    for row in df.itertuples(index=False, name=None):
                        copy.write_row(
                            (source_hash, *(int(value) for value in row))
                        )

                inserted_records = len(df)

            else:
                inserted_records = 0
                print("INFO: Source file already imported.")

            cur.execute(
                """
                SELECT COUNT(*)
                FROM raw.credit_card_clients
                WHERE source_sha256 = %s
                """,
                (source_hash,)
            )

            database_records = cur.fetchone()[0]

            if database_records != len(df):
                raise RuntimeError("Source reconciliation failed.")

    print(f"Source SHA-256: {source_hash}")
    print(f"Inserted records: {inserted_records}")
    print(f"Database records for source: {database_records}")
    print("PASS: Source-to-database reconciliation.")
    print("SUCCESS: Ingestion transaction committed.")


if __name__ == "__main__":
    main()
