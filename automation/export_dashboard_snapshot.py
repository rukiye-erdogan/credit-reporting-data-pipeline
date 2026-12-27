from pathlib import Path
from datetime import datetime, timezone
import json

import psycopg
from psycopg.rows import dict_row
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
CONFIG = dotenv_values(ROOT / ".env")

OUTPUT = ROOT / "dashboards/demo_data/snapshot.json"


def main():
    print("=== DASHBOARD SNAPSHOT EXPORT ===")

    with psycopg.connect(
        host="127.0.0.1",
        port=55432,
        dbname=CONFIG["POSTGRES_DB"],
        user=CONFIG["POSTGRES_USER"],
        password=CONFIG["POSTGRES_PASSWORD"],
        connect_timeout=10,
        row_factory=dict_row
    ) as conn:

        with conn.cursor() as cur:
            cur.execute(
                "SET TRANSACTION ISOLATION LEVEL "
                "REPEATABLE READ READ ONLY"
            )

            cur.execute("""
                SELECT *
                FROM analytics_reporting.rpt_portfolio_summary
            """)
            portfolio = cur.fetchall()

            cur.execute("""
                SELECT *
                FROM analytics_reporting.rpt_monthly_credit_metrics
                ORDER BY observation_month
            """)
            monthly = cur.fetchall()

            cur.execute("""
                SELECT
                    source_sha256,
                    COUNT(*) AS total_records,
                    COUNT(DISTINCT (
                        customer_id, observation_month
                    )) AS unique_records,
                    COUNT(*) FILTER (
                        WHERE payment_amount_twd < 0
                    ) AS negative_payments,
                    COUNT(*) FILTER (
                        WHERE bill_amount_twd < 0
                    ) AS negative_bills
                FROM analytics_core.fct_monthly_statements
                GROUP BY source_sha256
            """)
            quality = cur.fetchall()

    report = json.loads(
        (ROOT / "logs/reconciliation_report.json").read_text()
    )

    def require(condition, message):
        if not condition:
            raise RuntimeError(message)

    require(len(portfolio) == 1, "Invalid portfolio count.")
    require(len(monthly) == 6, "Invalid reporting period.")
    require(len(quality) == 1, "Invalid quality summary.")

    p = portfolio[0]
    q = quality[0]
    source_hash = p["source_sha256"]

    require(
        all(
            row["source_sha256"] == source_hash
            for row in portfolio + monthly + quality
        ),
        "Source checksum mismatch."
    )

    require(
        report["source_sha256"] == source_hash,
        "Reconciliation checksum mismatch."
    )

    require(report["status"] == "PASS", "Reconciliation failed.")
    require(report["audit_status"] == "PASS", "Audit failed.")

    require(
        report["source_records"]
        == report["target_records"]
        == p["total_customers"],
        "Customer count mismatch."
    )

    require(
        report["compared_values"]
        == report["source_records"] * report["compared_columns"],
        "Reconciliation value count mismatch."
    )

    require(
        q["total_records"] == p["total_customers"] * 6,
        "Monthly record count mismatch."
    )

    require(
        q["total_records"] == q["unique_records"],
        "Duplicate monthly records."
    )

    require(q["negative_payments"] == 0, "Negative payments.")

    require(
        sum(row["total_records"] for row in monthly)
        == q["total_records"],
        "Monthly aggregation mismatch."
    )

    require(
        sum(row["negative_bill_records"] for row in monthly)
        == q["negative_bills"],
        "Negative bill count mismatch."
    )

    snapshot = {
        "schema_version": 1,
        "data_mode": "historical_snapshot",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "portfolio": portfolio,
        "monthly": monthly,
        "quality": quality,
        "reconciliation": {
            key: report[key]
            for key in (
                "source_records",
                "target_records",
                "compared_columns",
                "compared_values",
                "status",
                "source_sha256",
                "audit_status",
                "reconciled_at"
            )
        }
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    temporary = OUTPUT.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(snapshot, indent=4, default=str),
        encoding="utf-8"
    )
    temporary.replace(OUTPUT)

    print("PASS: Source integrity.")
    print("PASS: Financial reconciliation.")
    print("PASS: Monthly record validation.")
    print("PASS: Aggregated data export.")
    print(f"Customers: {p['total_customers']:,}")
    print(f"Monthly observations: {q['total_records']:,}")
    print(f"Reporting months: {len(monthly)}")
    print(f"Reconciled values: {report['compared_values']:,}")
    print(f"Snapshot size: {OUTPUT.stat().st_size:,} bytes")
    print(f"Output: {OUTPUT}")
    print("SUCCESS: Dashboard snapshot created.")


if __name__ == "__main__":
    main()
