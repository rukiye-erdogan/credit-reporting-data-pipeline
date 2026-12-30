# Credit Reporting & Financial Data Quality Pipeline

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://credit-reporting-data-pipeline.streamlit.app)

[![dbt Docs](https://img.shields.io/badge/dbt-Interactive_Documentation-FF694B?logo=dbt&logoColor=white)](https://rukiye-erdogan.github.io/credit-reporting-data-pipeline/)

[![Credit Reporting Pipeline CI](https://github.com/rukiye-erdogan/credit-reporting-data-pipeline/actions/workflows/pipeline-ci.yml/badge.svg?branch=main)](https://github.com/rukiye-erdogan/credit-reporting-data-pipeline/actions/workflows/pipeline-ci.yml)

![Credit Reporting Cover](assets/Credit_Reporting_Cover.png)


### End-to-End Data Engineering | Financial Reconciliation | Business Intelligence

An independent data engineering portfolio project demonstrating
reproducible financial data processing, source-to-target reconciliation,
automated data quality validation, dimensional modeling, and interactive
financial reporting.

The project uses real historical research data rather than simulated
financial records.

## Project Results

| Metric | Result |
|---|---:|
| Historical customer records | 30,000 |
| Monthly financial observations | 180,000 |
| Reconciled source values | 750,000 |
| Compared source columns | 25 |
| Python tests passed locally | 16/16 |
| dbt data tests passed locally | 14/14 |
| dbt models | 5 |
| Automated pipeline stages | 10 |
| Observed historical default rate | 22.12% |
| Total historical credit limit | 5.02 billion TWD |

Two consecutive local repeat executions completed successfully
in approximately five seconds each, using an already initialized
database and installed dependencies.

These results are local observations, not production performance
benchmarks.

## Business Objective

Financial reporting depends on complete, consistent, traceable,
and accurate data.

This project demonstrates how historical credit data can be transformed
into validated reporting datasets while preserving source integrity,
preventing duplicate ingestion, and identifying processing failures
before downstream reporting.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data profiling, ingestion and reconciliation |
| Pandas | Data validation and transformation |
| PostgreSQL | Relational data storage |
| SQL | Financial data modeling |
| Docker | Reproducible database infrastructure |
| dbt Core | Transformations, testing and documentation |
| Pytest | Automated Python tests |
| Bash | Pipeline orchestration and execution monitoring |
| GitHub Actions | Continuous integration workflow |
| Streamlit | Interactive financial reporting |
| Plotly | Financial data visualization |

## Data Architecture

```mermaid
flowchart TD
    A[UCI Historical Credit Data] --> B[SHA-256 Integrity Check]
    B --> C[Python Data Profiling]
    C --> D[PostgreSQL Raw Layer]
    D --> E[Source-to-Target Reconciliation]
    E --> F[dbt Staging Layer]
    F --> G[Customer Snapshots]
    F --> H[Monthly Financial Statements]
    G --> I[Reporting Layer]
    H --> I
    I --> J[Streamlit Dashboard]
    K[Automated Quality Tests] --> F
    K --> G
    K --> H
    K --> I
```

## Data Modeling

The pipeline uses a layered architecture:

- Raw: original source values and ingestion metadata.
- Staging: standardized financial attributes.
- Core: customer snapshots and monthly financial observations.
- Reporting: aggregated portfolio and monthly financial metrics.

The original wide-format source is transformed into six monthly
observations per customer, covering April to September 2005.

## Financial Data Reconciliation

The reconciliation process compares all 25 original source columns
across 30,000 customer records against PostgreSQL.

Validation includes:

- Source file checksum verification.
- Source and target record counts.
- Customer identifier uniqueness.
- Exact source-to-target value comparison.
- Ingestion audit consistency.
- Monthly observation completeness.
- SQL-to-dbt transformation reconciliation.

A total of 750,000 source values were successfully reconciled locally.

## Data Quality and Financial Data Integrity

The pipeline validates:

- Source file integrity.
- Required data structures.
- Missing and duplicate records.
- Unique customer-month observations.
- Six monthly observations per customer.
- Non-negative payment amounts.
- Source-to-target consistency.

The source contains 3,932 negative bill observations.
These values are preserved rather than automatically classified
as invalid or removed.

## Automation and Monitoring

The central pipeline runner executes ten processing stages:

1. Source integrity verification.
2. Data profiling.
3. Python testing.
4. Database startup.
5. Raw schema initialization.
6. Data ingestion.
7. Source-to-target reconciliation.
8. SQL transformations.
9. dbt build and data testing.
10. dbt documentation generation.

Each execution records processing status, exit codes, individual
stage durations, timestamps, and separate stage logs.

A local lock prevents overlapping pipeline executions.

### Idempotency

Repeated ingestion of the same source file does not create
duplicate records.

The tested repeat executions preserved the original 30,000
customer records and inserted zero additional rows.

### Error Handling

A controlled failure test using an intentionally invalid checksum
confirmed that the pipeline:

- Detects source integrity failures.
- Stops immediately.
- Prevents downstream processing.
- Returns a non-zero exit code.
- Releases its execution lock.

## Continuous Integration

A GitHub Actions workflow is configured to execute the pipeline
in an isolated Linux environment.

The workflow is designed to verify:

- Official source data acquisition.
- Dependency installation.
- Python and dbt testing.
- Clean database ingestion.
- Repeat execution and idempotency.
- Pipeline execution status.

See the repository Actions tab for actual CI execution results.

## Interactive Financial Dashboard

The Streamlit dashboard provides:

- Historical portfolio summary.
- Total and average credit limits.
- Observed historical default distribution.
- Monthly bill and payment amounts.
- Delayed payment trends.
- Data quality checks.
- Recorded reconciliation results.
- Aggregated financial data export.

### Dashboard Deployment Architecture

The dashboard supports two operating modes using a shared
Streamlit application and consistent financial reporting logic.

| Mode | Data Source | Environment |
|---|---|---|
| Local Database Mode | PostgreSQL and dbt reporting models | Local development |
| Public Demo Mode | Validated aggregated JSON snapshot | Streamlit Community Cloud |

The public demo preserves interactive financial analytics,
reporting filters, data quality indicators, and CSV exports
without requiring external database infrastructure.

The snapshot contains aggregated historical research data only.
Individual customer records, database credentials, and local
execution logs are not included.

Recorded reconciliation results are explicitly distinguished
from live database validation.

The snapshot can be regenerated using:

    .venv/bin/python automation/export_dashboard_snapshot.py

This architecture separates financial data processing from
public dashboard delivery while preserving reproducibility
and minimizing deployment costs.


## Portfolio Screenshots

### Portfolio Overview

![Portfolio Overview](assets/01_Portfolio_Overview.png)

### Data Quality and Financial Reconciliation

![Data Quality and Reconciliation](assets/02_Data_Quality_Reconciliation.png)

### Monthly Financial Data

![Monthly Financial Data](assets/03_Monthly_Financial_Data.png)

### dbt Data Lineage

![dbt Data Lineage](assets/04_dbt_Data_Lineage.png)

### dbt Documentation

![dbt Documentation](assets/05_dbt_Documentation.png)

## Repository Structure

```text
credit-reporting-data-pipeline/
├── .github/workflows/
├── .streamlit/
├── assets/
├── automation/
├── dashboards/
├── data/
├── dbt/
├── docs/
├── logs/
├── sql/
├── src/
├── tests/
├── compose.yaml
├── requirements.txt
└── README.md
```

Local environments, database credentials, raw datasets, generated
logs, and dbt build artifacts are excluded from version control.

## Getting Started

### Prerequisites

- Python 3.13
- Docker with Docker Compose
- Git
- Internet access for dependency and dataset downloads

### Install Dependencies

Run from the repository root.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

python3 -m venv dbt/.venv
dbt/.venv/bin/python -m pip install -r dbt/requirements.txt
```

### Configure Local Credentials

Create a local `.env` file with the following variables:

```text
POSTGRES_DB=credit_reporting
POSTGRES_USER=credit_app
POSTGRES_PASSWORD=your_secure_local_password
```

Choose a strong local password.

Never commit the actual `.env` file.

Create the local dbt profile if it does not exist:

```bash
test -f dbt/profiles.yml || \
  cp dbt/profiles.example.yml dbt/profiles.yml
```

### Acquire the Dataset

```bash
.venv/bin/python automation/fetch_dataset.py
```

### Execute the Pipeline

```bash
bash automation/run_pipeline.sh
```

### Launch the Dashboard

```bash
python3 -m venv dashboards/.venv

dashboards/.venv/bin/python -m pip install \
  -r dashboards/requirements.txt

dashboards/.venv/bin/python -m streamlit run \
  dashboards/app.py \
  --server.address 127.0.0.1 \
  --server.port 8503
```

Local access (requires a running local server): `http://127.0.0.1:8503`

**Public dashboard:** [Open Streamlit Dashboard](https://credit-reporting-data-pipeline.streamlit.app)

Note: The public demo may need to wake up after inactivity.

### Explore dbt Documentation

After a successful pipeline execution:

```bash
.venv/bin/python -m http.server 8081 \
  --bind 127.0.0.1 \
  --directory dbt/target
```

Local access (requires a running local server): `http://127.0.0.1:8081`

**Public documentation:** [Explore Interactive dbt Documentation](https://rukiye-erdogan.github.io/credit-reporting-data-pipeline/)

## Data Source and Attribution

Yeh, I. (2009). Default of Credit Card Clients [Dataset].
UCI Machine Learning Repository.

- DOI: https://doi.org/10.24432/C55S3H
- Dataset: https://archive.ics.uci.edu/dataset/350/defaultofcreditcardclients
- Dataset license: CC BY 4.0
- Observation period: April to September 2005
- Currency: New Taiwan Dollar (TWD)

Transformations and derived reporting metrics were created for
this independent portfolio project.

## Scope and Limitations

This is an educational and professional portfolio demonstration
using historical public research data.

It is not a production credit bureau reporting system, a regulatory
submission platform, or a credit decision engine.

Historical default rates do not predict current credit risk.
Monthly bill and payment amounts do not constitute a complete
transaction ledger and must not be interpreted as an outstanding
account balance.

The project demonstrates engineering and analytical methods,
not regulatory compliance certification.

## Author

**Rukiye Erdogan**

Business Data Analyst (IHK) | Big Data Engineer (IHK)

Focus areas:

- Data Engineering
- Financial Data Quality
- Business Intelligence
- Data Pipeline Automation
- SQL and Python Analytics

Open to international remote employment and freelance opportunities.
