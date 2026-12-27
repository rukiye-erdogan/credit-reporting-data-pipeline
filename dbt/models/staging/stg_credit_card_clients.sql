SELECT
    source_sha256,
    customer_id,
    limit_bal AS credit_limit_twd,

    pay_0, pay_2, pay_3,
    pay_4, pay_5, pay_6,

    bill_amt1, bill_amt2, bill_amt3,
    bill_amt4, bill_amt5, bill_amt6,

    pay_amt1, pay_amt2, pay_amt3,
    pay_amt4, pay_amt5, pay_amt6,

    default_payment_next_month

FROM {{ source('raw', 'credit_card_clients') }}
