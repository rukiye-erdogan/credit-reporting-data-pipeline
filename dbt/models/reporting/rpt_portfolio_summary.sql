SELECT
    source_sha256,
    COUNT(*) AS total_customers,
    SUM(credit_limit_twd) AS total_credit_limit_twd,
    ROUND(AVG(credit_limit_twd), 2)
        AS avg_credit_limit_twd,
    SUM(default_payment_next_month)
        AS observed_defaults,
    ROUND(
        AVG(default_payment_next_month) * 100,
        2
    ) AS observed_default_rate_pct

FROM {{ ref('dim_customer_snapshots') }}

GROUP BY source_sha256
