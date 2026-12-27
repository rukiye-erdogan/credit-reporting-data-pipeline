SELECT
    s.source_sha256,
    s.customer_id,
    m.observation_month,
    m.payment_status_code,
    m.bill_amount_twd,
    m.payment_amount_twd

FROM {{ ref('stg_credit_card_clients') }} AS s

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
)
