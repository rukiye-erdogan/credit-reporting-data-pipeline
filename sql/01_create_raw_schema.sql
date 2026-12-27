BEGIN;

CREATE SCHEMA IF NOT EXISTS audit;
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS reporting;

CREATE TABLE IF NOT EXISTS audit.ingestion_batches (
    source_sha256 CHAR(64) PRIMARY KEY,
    source_filename TEXT NOT NULL,
    source_record_count INTEGER NOT NULL
        CHECK (source_record_count > 0),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS raw.credit_card_clients (
    source_sha256 CHAR(64) NOT NULL
        REFERENCES audit.ingestion_batches(source_sha256),

    customer_id INTEGER NOT NULL,
    limit_bal BIGINT NOT NULL,

    sex SMALLINT NOT NULL,
    education SMALLINT NOT NULL,
    marriage SMALLINT NOT NULL,
    age SMALLINT NOT NULL,

    pay_0 SMALLINT NOT NULL,
    pay_2 SMALLINT NOT NULL,
    pay_3 SMALLINT NOT NULL,
    pay_4 SMALLINT NOT NULL,
    pay_5 SMALLINT NOT NULL,
    pay_6 SMALLINT NOT NULL,

    bill_amt1 BIGINT NOT NULL,
    bill_amt2 BIGINT NOT NULL,
    bill_amt3 BIGINT NOT NULL,
    bill_amt4 BIGINT NOT NULL,
    bill_amt5 BIGINT NOT NULL,
    bill_amt6 BIGINT NOT NULL,

    pay_amt1 BIGINT NOT NULL,
    pay_amt2 BIGINT NOT NULL,
    pay_amt3 BIGINT NOT NULL,
    pay_amt4 BIGINT NOT NULL,
    pay_amt5 BIGINT NOT NULL,
    pay_amt6 BIGINT NOT NULL,

    default_payment_next_month SMALLINT NOT NULL
        CHECK (default_payment_next_month IN (0, 1)),

    PRIMARY KEY (source_sha256, customer_id)
);

COMMIT;
