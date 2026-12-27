SELECT
    source_sha256,
    customer_id

FROM {{ ref('fct_monthly_statements') }}

GROUP BY source_sha256, customer_id

HAVING COUNT(*) <> 6
