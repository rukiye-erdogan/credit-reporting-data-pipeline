SELECT
    source_sha256,
    observation_month,

    COUNT(*) AS total_records,

    SUM(bill_amount_twd)
        AS total_bill_amount_twd,

    SUM(payment_amount_twd)
        AS total_payment_amount_twd,

    COUNT(*) FILTER (
        WHERE payment_status_code > 0
    ) AS delayed_payment_records,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE payment_status_code > 0
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS delayed_payment_rate_pct,

    COUNT(*) FILTER (
        WHERE bill_amount_twd < 0
    ) AS negative_bill_records

FROM {{ ref('fct_monthly_statements') }}

GROUP BY source_sha256, observation_month
