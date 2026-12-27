#!/usr/bin/env bash

set -euo pipefail
umask 077

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="$ROOT/.venv/bin/python"
DBT="$ROOT/dbt/.venv/bin/dbt"

SOURCE="$ROOT/data/raw/default_of_credit_card_clients.xls"

EXPECTED_HASH="30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933"

mkdir -p logs

LOCK_DIR="$ROOT/logs/.pipeline.lock"

if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    echo "ERROR: Pipeline lock exists."
    echo "Check whether another pipeline run is active."
    exit 1
fi

RUN_DIR=""
START_TIME=$(date +%s)
CURRENT_STEP="initialization"

finish() {
    local result=$?
    trap - EXIT
    local elapsed=$(( $(date +%s) - START_TIME ))
    local status="SUCCESS"

    if [ "$result" -ne 0 ]; then
        status="FAILURE"
    fi

    echo ""
    echo "=========================================="
    echo "PIPELINE STATUS: $status"
    echo "Total duration: ${elapsed}s"
    echo "Last step: $CURRENT_STEP"

    if [ -n "$RUN_DIR" ]; then
        {
            echo "status=$status"
            echo "exit_code=$result"
            echo "duration_seconds=$elapsed"
            echo "last_step=$CURRENT_STEP"
            echo "finished_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
        } > "$RUN_DIR/run_summary.txt"

        echo "Run logs: $RUN_DIR"
    fi

    echo "=========================================="

    rmdir "$LOCK_DIR" 2>/dev/null || true
    exit "$result"
}

trap finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

RUN_DIR=$(mktemp -d "$ROOT/logs/run_$(date -u +%Y%m%dT%H%M%SZ)_XXXXXX")

printf 'step\tstatus\tduration_seconds\n' \
    > "$RUN_DIR/step_summary.tsv"

run_step() {
    local name="$1"
    shift

    CURRENT_STEP="$name"

    local started
    local duration
    local result

    started=$(date +%s)

    echo ""
    echo "RUNNING: $name"

    if "$@" > "$RUN_DIR/${name}.log" 2>&1; then
        duration=$(( $(date +%s) - started ))

        printf '%s\tPASS\t%s\n' "$name" "$duration" \
            >> "$RUN_DIR/step_summary.tsv"

        echo "PASS: $name (${duration}s)"
    else
        result=$?
        duration=$(( $(date +%s) - started ))

        printf '%s\tFAIL\t%s\n' "$name" "$duration" \
            >> "$RUN_DIR/step_summary.tsv"

        echo "FAIL: $name (${duration}s)"
        echo "Error log: $RUN_DIR/${name}.log"

        return "$result"
    fi
}

verify_source() {
    "$PYTHON" - "$SOURCE" "$EXPECTED_HASH" <<'PY'
import hashlib
import sys
from pathlib import Path

source = Path(sys.argv[1])
expected = sys.argv[2]

with source.open("rb") as file:
    actual = hashlib.file_digest(file, "sha256").hexdigest()

if actual != expected:
    raise RuntimeError("Source SHA-256 mismatch.")

print(f"Source SHA-256: {actual}")
print("PASS: Source file integrity verified.")
PY
}

apply_sql() {
    docker compose exec -T postgres \
        psql \
        -v ON_ERROR_STOP=1 \
        -U "$POSTGRES_USER" \
        -d "$POSTGRES_DB" < "$1"
}

echo "=========================================="
echo "CREDIT REPORTING DATA PIPELINE"
echo "=========================================="
echo "Started: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Run directory: $RUN_DIR"

CURRENT_STEP="environment_validation"

test -x "$PYTHON"
test -x "$DBT"
test -f "$ROOT/.env"

set -a
source "$ROOT/.env"
set +a

: "${POSTGRES_USER:?Missing POSTGRES_USER}"
: "${POSTGRES_PASSWORD:?Missing POSTGRES_PASSWORD}"
: "${POSTGRES_DB:?Missing POSTGRES_DB}"

export DBT_ENV_SECRET_POSTGRES_PASSWORD="$POSTGRES_PASSWORD"
export DBT_SEND_ANONYMOUS_USAGE_STATS=false

run_step "01_source_integrity" verify_source

run_step "02_data_profiling" \
    "$PYTHON" src/data_profiling.py

run_step "03_python_tests" \
    "$PYTHON" -m pytest -q tests/

run_step "04_database_startup" \
    docker compose up -d --wait --wait-timeout 120

run_step "05_raw_schema" \
    apply_sql sql/01_create_raw_schema.sql

run_step "06_data_ingestion" \
    "$PYTHON" src/ingest_credit_data.py

run_step "07_reconciliation" \
    "$PYTHON" src/reconcile_credit_data.py

run_step "08_sql_transformations" \
    apply_sql sql/02_transform_financial_data.sql

run_step "09_dbt_build" \
    "$DBT" build --project-dir dbt --profiles-dir dbt

run_step "10_dbt_documentation" \
    "$DBT" docs generate --project-dir dbt --profiles-dir dbt

CURRENT_STEP="completed"

echo ""
echo "=== STEP SUMMARY ==="
cat "$RUN_DIR/step_summary.tsv"

echo ""
echo "=== PYTHON TEST RESULTS ==="
tail -n 5 "$RUN_DIR/03_python_tests.log"

echo ""
echo "=== INGESTION RESULTS ==="
tail -n 6 "$RUN_DIR/06_data_ingestion.log"

echo ""
echo "=== RECONCILIATION RESULTS ==="
tail -n 15 "$RUN_DIR/07_reconciliation.log"

echo ""
echo "=== DBT BUILD RESULTS ==="
tail -n 8 "$RUN_DIR/09_dbt_build.log"

