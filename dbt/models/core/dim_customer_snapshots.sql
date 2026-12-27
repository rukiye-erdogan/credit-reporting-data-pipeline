SELECT
    source_sha256,
    customer_id,
    credit_limit_twd,
    default_payment_next_month

FROM {{ ref('stg_credit_card_clients') }}
