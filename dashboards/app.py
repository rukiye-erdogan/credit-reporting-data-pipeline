from pathlib import Path
import json
import os

import pandas as pd
import psycopg
import plotly.graph_objects as go
import streamlit as st
from dotenv import dotenv_values


ROOT = Path(__file__).resolve().parents[1]
CONFIG = dotenv_values(ROOT / ".env")

DATA_MODE = os.getenv(
    "CREDIT_REPORTING_DATA_MODE",
    "database" if (ROOT / ".env").is_file()
    else "snapshot"
).strip().lower()

SNAPSHOT_PATH = (
    ROOT / "dashboards/demo_data/snapshot.json"
)

if DATA_MODE not in {"database", "snapshot"}:
    raise ValueError("Unsupported dashboard data mode.")

IS_DEMO = DATA_MODE == "snapshot"

NAVY = "#0B1626"
PETROL = "#458F99"
GOLD = "#C9A66B"
WHITE = "#EAF0F7"

st.set_page_config(
    page_title="Credit Reporting & Financial Data Quality",
    page_icon="📊",
    layout="wide"
)


def query(cur, statement):
    cur.execute(statement)
    return pd.DataFrame(
        cur.fetchall(),
        columns=[column.name for column in cur.description]
    )


def load_data():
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

            portfolio = query(cur, """
                SELECT *
                FROM analytics_reporting.rpt_portfolio_summary
            """)

            monthly = query(cur, """
                SELECT *
                FROM analytics_reporting.rpt_monthly_credit_metrics
                ORDER BY observation_month
            """)

            quality = query(cur, """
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

    return portfolio, monthly, quality


def load_snapshot():
    snapshot = json.loads(
        SNAPSHOT_PATH.read_text(encoding="utf-8")
    )

    if snapshot["schema_version"] != 1:
        raise ValueError("Unsupported snapshot schema.")

    if snapshot["data_mode"] != "historical_snapshot":
        raise ValueError("Invalid snapshot data mode.")

    portfolio = pd.DataFrame(snapshot["portfolio"])
    monthly = pd.DataFrame(snapshot["monthly"])
    quality = pd.DataFrame(snapshot["quality"])

    return portfolio, monthly, quality, snapshot


snapshot = None

try:
    if IS_DEMO:
        portfolio, monthly, quality, snapshot = load_snapshot()
    else:
        portfolio, monthly, quality = load_data()
except Exception:
    if IS_DEMO:
        st.error("Historical dashboard snapshot could not be loaded.")
    else:
        st.error(
            "Database connection failed. "
            "Please verify Docker, PostgreSQL and the dbt models."
        )
    st.stop()

if (
    len(portfolio) != 1
    or len(quality) != 1
    or monthly.empty
):
    st.error("Expected exactly one historical source dataset.")
    st.stop()

p = portfolio.iloc[0]
q = quality.iloc[0]

source_hash = str(p["source_sha256"]).strip()

monthly["month"] = pd.to_datetime(
    monthly["observation_month"]
).dt.strftime("%b %Y")

for column in [
    "total_bill_amount_twd",
    "total_payment_amount_twd",
    "delayed_payment_rate_pct",
    "negative_bill_records",
    "total_records"
]:
    monthly[column] = pd.to_numeric(monthly[column])


st.title("Credit Reporting & Financial Data Quality")

st.caption(
    "Portfolio Analytics | PostgreSQL & dbt Core | "
    "Historical UCI research data, Taiwan, 2005"
)

if IS_DEMO:
    st.info(
        "Public Demo | Historical Snapshot | "
        "Aggregated data exported from PostgreSQL and dbt. "
        "No live database connection."
    )
    st.caption(
        "Snapshot exported (UTC): " + snapshot["exported_at"]
    )
else:
    st.caption("Local Database Mode | PostgreSQL connected")

metrics = st.columns(4)

metrics[0].metric(
    "Historical Customers",
    f"{p['total_customers']:,}",
    border=True
)

metrics[1].metric(
    "Total Credit Limit",
    f"{float(p['total_credit_limit_twd']) / 1e9:.2f}B TWD",
    border=True
)

metrics[2].metric(
    "Monthly Observations",
    f"{q['total_records']:,}",
    border=True
)

metrics[3].metric(
    "Observed Default Rate",
    f"{float(p['observed_default_rate_pct']):.2f}%",
    border=True
)

overview, dq, records = st.tabs([
    "Portfolio Overview",
    "Data Quality & Reconciliation",
    "Monthly Financial Data"
])


def style_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=NAVY,
        plot_bgcolor=NAVY,
        font=dict(color=WHITE),
        margin=dict(l=20, r=20, t=60, b=20),
        height=360,
        legend=dict(orientation="h")
    )
    return fig


with overview:
    selected = st.multiselect(
        "Reporting period",
        options=monthly["month"].tolist(),
        default=monthly["month"].tolist()
    )

    filtered = monthly[
        monthly["month"].isin(selected)
    ]

    if filtered.empty:
        st.info("Select at least one reporting month.")
    else:
        left, right = st.columns(2)

        with left:
            fig = go.Figure()

            fig.add_bar(
                name="Bill Amount",
                x=filtered["month"],
                y=filtered["total_bill_amount_twd"],
                marker_color=PETROL
            )

            fig.add_bar(
                name="Payment Amount",
                x=filtered["month"],
                y=filtered["total_payment_amount_twd"],
                marker_color=GOLD
            )

            fig.update_layout(
                title="Monthly Financial Performance",
                barmode="group",
                yaxis_title="TWD"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch",
                theme=None
            )

        with right:
            fig = go.Figure(go.Scatter(
                x=filtered["month"],
                y=filtered["delayed_payment_rate_pct"],
                mode="lines+markers",
                line=dict(color=GOLD, width=3),
                marker=dict(size=8)
            ))

            fig.update_layout(
                title="Delayed Payment Rate",
                yaxis_title="Percentage (%)"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch",
                theme=None
            )

    left, right = st.columns(2)

    with left:
        defaults = int(p["observed_defaults"])
        non_defaults = int(p["total_customers"]) - defaults

        fig = go.Figure(go.Pie(
            labels=["No Observed Default", "Observed Default"],
            values=[non_defaults, defaults],
            hole=0.72,
            marker_colors=[PETROL, GOLD]
        ))

        fig.update_layout(title="Historical Default Distribution")

        st.plotly_chart(
            style_chart(fig),
            width="stretch",
            theme=None
        )

    with right:
        st.subheader("Portfolio Summary")

        st.metric(
            "Observed Defaults",
            f"{defaults:,}"
        )

        st.metric(
            "Average Credit Limit",
            f"{float(p['avg_credit_limit_twd']):,.2f} TWD"
        )

        st.caption(
            "Portfolio indicators refer to the complete "
            "historical dataset, not just selected months."
        )


with dq:
    st.subheader(
        "Snapshot Data Quality Checks"
        if IS_DEMO else "Live Data Quality Checks"
    )

    if IS_DEMO:
        st.caption(
            "Checks evaluated using exported aggregate counts."
        )

    checks = {
        "Monthly Record Count": bool(
            q["total_records"] == p["total_customers"] * 6
        ),
        "Unique Monthly Observations": bool(
            q["total_records"] == q["unique_records"]
        ),
        "Non-negative Payment Amounts": bool(
            q["negative_payments"] == 0
        )
    }

    for name, passed in checks.items():
        if passed:
            st.success(f"PASS | {name}")
        else:
            st.error(f"FAIL | {name}")

    st.metric(
        "Negative Bill Observations",
        f"{q['negative_bills']:,}"
    )

    st.caption(
        "Negative bill amounts are retained as source values "
        "and are not automatically treated as errors."
    )

    st.subheader("Recorded Source-to-Target Reconciliation")

    report_path = ROOT / "logs/reconciliation_report.json"

    try:
        report = (
            snapshot["reconciliation"]
            if IS_DEMO
            else json.loads(report_path.read_text())
        )

        if report.get("source_sha256") == source_hash:
            st.metric(
                "Previously Reconciled Values",
                f"{report['compared_values']:,}"
            )
            st.write("Recorded status:", report["status"])
            st.caption(
                "Recorded reconciliation time (UTC): "
                + report["reconciled_at"]
            )
        else:
            st.warning("Reconciliation report source mismatch.")

    except (OSError, ValueError, KeyError):
        st.info("No matching reconciliation report available.")


with records:
    st.subheader("Monthly Financial Summary")

    display = monthly[[
        "month",
        "total_records",
        "total_bill_amount_twd",
        "total_payment_amount_twd",
        "delayed_payment_rate_pct",
        "negative_bill_records"
    ]].copy()

    display.columns = [
        "Month",
        "Records",
        "Bill Amount (TWD)",
        "Payment Amount (TWD)",
        "Delayed Payments (%)",
        "Negative Bills"
    ]

    st.dataframe(
        display,
        hide_index=True,
        width="stretch"
    )

    st.download_button(
        "Download Aggregated Monthly Data",
        data=display.to_csv(index=False),
        file_name="monthly_financial_summary.csv",
        mime="text/csv"
    )


st.divider()

st.caption(
    "Source: UCI Default of Credit Card Clients | "
    "I-Cheng Yeh | CC BY 4.0 | DOI: 10.24432/C55S3H"
)

st.caption(
    "Educational portfolio project. Not a production "
    "credit bureau system. Historical default rates are "
    "not current risk predictions. Bill and payment amounts "
    "cannot be interpreted as an outstanding balance."
)
