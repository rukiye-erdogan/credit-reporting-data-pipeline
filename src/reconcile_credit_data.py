import json
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import psycopg
from psycopg import sql


def reconcile_frames(source, target):
    if list(source.columns) != list(target.columns):
        raise ValueError("Schema mismatch.")

    if len(source) != len(target):
        raise ValueError("Record count mismatch.")

    if source["ID"].duplicated().any():
        raise ValueError("Duplicate source customer IDs.")

    if target["ID"].duplicated().any():
        raise ValueError("Duplicate target customer IDs.")

    source = source.sort_values("ID").reset_index(drop=True)
    target = target.sort_values("ID").reset_index(drop=True)

    try:
        pd.testing.assert_frame_equal(
            source,
            target,
            check_dtype=False,
            check_exact=True
        )
    except AssertionError:
        raise ValueError("Source-to-target value mismatch.") from None

    return {
        "source_records": len(source),
        "target_records": len(target),
        "compared_columns": len(source.columns),
        "compared_values": int(source.size),
        "status": "PASS"
    }


def main():
    from ingest_credit_data import (
        CONFIG,
        DATA_PATH,
        SOURCE_COLUMNS,
        DB_COLUMNS,
        checksum,
        load_dataset
    )

    source_hash = checksum(DATA_PATH)
    source = load_dataset(DATA_PATH)

    if checksum(DATA_PATH) != source_hash:
        raise ValueError("Source file changed during reconciliation.")

    with psycopg.connect(
        host="127.0.0.1",
        port=55432,
        dbname=CONFIG["POSTGRES_DB"],
        user=CONFIG["POSTGRES_USER"],
        password=CONFIG["POSTGRES_PASSWORD"],
        connect_timeout=10
    ) as conn:

        with conn.cursor() as cur:
            cur.execute(
                "SET TRANSACTION ISOLATION LEVEL "
                "REPEATABLE READ READ ONLY"
            )

            cur.execute(
                """
                SELECT source_record_count
                FROM audit.ingestion_batches
                WHERE source_sha256 = %s
                """,
                (source_hash,)
            )

            batch = cur.fetchone()

            if batch is None or batch[0] != len(source):
                raise ValueError("Ingestion audit mismatch.")

            query = sql.SQL(
                "SELECT {} FROM raw.credit_card_clients "
                "WHERE source_sha256 = %s"
            ).format(
                sql.SQL(", ").join(
                    map(sql.Identifier, DB_COLUMNS)
                )
            )

            cur.execute(query, (source_hash,))

            target = pd.DataFrame(
                cur.fetchall(),
                columns=SOURCE_COLUMNS
            )

    report = reconcile_frames(source, target)

    report["source_sha256"] = source_hash
    report["audit_status"] = "PASS"
    report["reconciled_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    report_path = (
        Path(__file__).resolve().parents[1]
        / "logs"
        / "reconciliation_report.json"
    )

    report_path.parent.mkdir(parents=True, exist_ok=True)

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=4))
    print("SUCCESS: All source values match PostgreSQL.")


if __name__ == "__main__":
    main()
