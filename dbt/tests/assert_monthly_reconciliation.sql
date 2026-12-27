WITH dbt_records AS (
    SELECT *
    FROM {{ ref('fct_monthly_statements') }}
),

original_records AS (
    SELECT *
    FROM core.monthly_statements
)

(
    SELECT * FROM dbt_records
    EXCEPT ALL
    SELECT * FROM original_records
)

UNION ALL

(
    SELECT * FROM original_records
    EXCEPT ALL
    SELECT * FROM dbt_records
)
