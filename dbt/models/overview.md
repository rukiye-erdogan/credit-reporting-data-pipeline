{% docs __overview__ %}

# Credit Reporting & Financial Data Quality Pipeline

An independent data engineering portfolio project
demonstrating reproducible financial data processing,
data quality validation, reconciliation and reporting.

## Data Source

UCI Machine Learning Repository:
Default of Credit Card Clients.

- 30,000 historical customer records
- 180,000 monthly observations
- April to September 2005
- Currency: Taiwan Dollar (TWD)
- License: CC BY 4.0
- DOI: 10.24432/C55S3H

## Technology Stack

Python, Pandas, PostgreSQL, Docker, SQL,
dbt Core and Pytest.

## Architecture

Raw Source → Staging → Core → Reporting

## Data Quality

- Source file integrity verification
- Idempotent data ingestion
- Source-to-target reconciliation
- Automated Python and dbt tests
- Monthly record integrity checks

## Scope and Limitations

This is an educational portfolio project using
historical public research data.

It is not a production credit bureau reporting system.

Observed default rates describe the historical dataset
and are not predictions of current credit risk.

Bill amounts and payment amounts do not represent
a complete transaction ledger or outstanding balance.

{% enddocs %}
