SELECT
    source_sha256,
    customer_id,
    observation_month

FROM {{ ref('fct_monthly_statements') }}

GROUP BY
    source_sha256,
    customer_id,
    observation_month

HAVING COUNT(*) > 1
