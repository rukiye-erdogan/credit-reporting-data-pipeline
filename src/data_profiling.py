"""
Credit Reporting Data Pipeline
Module: Data Profiling
Author: Rukiye Erdogan

Purpose:
    Inspect source data quality without modifying raw data.
"""

from pathlib import Path
import hashlib
import json
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "default_of_credit_card_clients.xls"
)

REPORT_PATH = PROJECT_ROOT / "logs" / "data_profile.json"


def load_dataset(path):
    return pd.read_excel(
        path,
        sheet_name="Data",
        header=1,
        engine="calamine"
    )


def calculate_checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def profile_dataset(df):
    status_columns = [
        "PAY_0", "PAY_2", "PAY_3",
        "PAY_4", "PAY_5", "PAY_6"
    ]

    return {
        "total_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "unique_customers": int(df["ID"].nunique()),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_records": int(df.duplicated().sum()),
        "duplicate_customer_ids": int(
            df["ID"].duplicated().sum()
        ),
        "default_rate_pct": round(
            float(df["default payment next month"].mean())
            * 100, 2
        ),
        "column_names": df.columns.tolist(),
        "data_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "missing_values_by_column": {
            column: int(count)
            for column, count in df.isna().sum().items()
        },
        "payment_status_codes": {
            column: sorted(
                int(value)
                for value in df[column].dropna().unique()
            )
            for column in status_columns
        },
        "negative_bill_amounts": {
            column: int((df[column] < 0).sum())
            for column in df.columns
            if column.startswith("BILL_AMT")
        },
        "negative_payment_amounts": {
            column: int((df[column] < 0).sum())
            for column in df.columns
            if column.startswith("PAY_AMT")
        }
    }


def main():
    print("=== CREDIT REPORTING DATA PROFILING ===")

    df = load_dataset(DATA_PATH)
    report = profile_dataset(df)
    report["source_sha256"] = calculate_checksum(DATA_PATH)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    REPORT_PATH.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=4))
    print(f"\nReport saved: {REPORT_PATH}")
    print("SUCCESS: Data profiling completed.")


if __name__ == "__main__":
    main()
