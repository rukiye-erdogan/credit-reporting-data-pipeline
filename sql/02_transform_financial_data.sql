BEGIN;

CREATE OR REPLACE VIEW staging.credit_card_clients AS
SELECT
    source_sha256,
    customer_id,
    limit_bal AS credit_limit_twd,

    pay_0,
    pay_2,
    pay_3,
    pay_4,
    pay_5,
    pay_6,

    bill_amt1,
    bill_amt2,
    bill_amt3,
    bill_amt4,
    bill_amt5,
    bill_amt6,

    pay_amt1,
    pay_amt2,
    pay_amt3,
    pay_amt4,
    pay_amt5,
    pay_amt6,

    default_payment_next_month

FROM raw.credit_card_clients;


CREATE OR REPLACE VIEW core.customer_snapshots AS
SELECT
    source_sha256,
    customer_id,
    credit_limit_twd,
    default_payment_next_month
FROM staging.credit_card_clients;


CREATE OR REPLACE VIEW core.monthly_statements AS
SELECT
    s.source_sha256,
    s.customer_id,
    m.observation_month,
    m.payment_status_code,
    m.bill_amount_twd,
    m.payment_amount_twd

FROM staging.credit_card_clients AS s

CROSS JOIN LATERAL (
    VALUES
        (DATE '2005-09-01', pay_0, bill_amt1, pay_amt1),
        (DATE '2005-08-01', pay_2, bill_amt2, pay_amt2),
        (DATE '2005-07-01', pay_3, bill_amt3, pay_amt3),
        (DATE '2005-06-01', pay_4, bill_amt4, pay_amt4),
        (DATE '2005-05-01', pay_5, bill_amt5, pay_amt5),
        (DATE '2005-04-01', pay_6, bill_amt6, pay_amt6)

) AS m (
    observation_month,
    payment_status_code,
    bill_amount_twd,
    payment_amount_twd
);


DO $$
BEGIN
    IF (
        SELECT COUNT(*)
        FROM core.monthly_statements
    ) <> (
        SELECT COUNT(*) * 6
        FROM raw.credit_card_clients
    ) THEN
        RAISE EXCEPTION 'Monthly record count mismatch.';
    END IF;

    IF EXISTS (
        SELECT source_sha256, customer_id
        FROM core.monthly_statements
        GROUP BY source_sha256, customer_id
        HAVING COUNT(*) <> 6
    ) THEN
        RAISE EXCEPTION 'Incomplete monthly history.';
    END IF;

    IF EXISTS (
        SELECT
            source_sha256,
            customer_id,
            observation_month
        FROM core.monthly_statements
        GROUP BY
            source_sha256,
            customer_id,
            observation_month
        HAVING COUNT(*) > 1
    ) THEN
        RAISE EXCEPTION 'Duplicate monthly observation.';
    END IF;

    RAISE NOTICE 'PASS: Monthly data integrity checks.';
END $$;

COMMIT;
