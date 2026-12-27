SELECT *
FROM {{ ref('fct_monthly_statements') }}
WHERE payment_amount_twd < 0
