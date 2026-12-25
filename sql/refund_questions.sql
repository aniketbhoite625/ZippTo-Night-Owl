
-- Q2: Net GMV by city since launch, ranked

WITH refund_totals AS (
    SELECT
        SUBSTR(order_id, 1, LENGTH(order_id) - 2)
            AS original_order_id,
        SUM(ABS(gmv)) AS refund_amount
    FROM refunds
    WHERE SUBSTR(order_id, -2) = '-R'
    GROUP BY original_order_id
)
SELECT
    o.city,
    COUNT(*) AS total_orders,
    ROUND(SUM(o.gmv), 2) AS gross_gmv,
    ROUND(SUM(COALESCE(r.refund_amount, 0)), 2)
        AS refunded_gmv,
    ROUND(
        SUM(o.gmv - COALESCE(r.refund_amount, 0)),
        2
    ) AS net_gmv
FROM orders o
LEFT JOIN refund_totals r
    ON o.order_id = r.original_order_id
WHERE o.since_launch = 1
GROUP BY o.city
ORDER BY net_gmv DESC;


-- Q9: Refund rate by day and night

WITH refund_totals AS (
    SELECT
        SUBSTR(order_id, 1, LENGTH(order_id) - 2)
            AS original_order_id,
        SUM(ABS(gmv)) AS refund_amount
    FROM refunds
    WHERE SUBSTR(order_id, -2) = '-R'
    GROUP BY original_order_id
)
SELECT
    o.hour_band,
    COUNT(*) AS total_orders,
    ROUND(SUM(o.gmv), 2) AS gross_gmv,
    ROUND(SUM(COALESCE(r.refund_amount, 0)), 2)
        AS refunded_gmv,
    ROUND(
        100.0 *
        SUM(COALESCE(r.refund_amount, 0))
        / NULLIF(SUM(o.gmv), 0),
        2
    ) AS refund_rate_pct
FROM orders o
LEFT JOIN refund_totals r
    ON o.order_id = r.original_order_id
WHERE o.since_launch = 1
GROUP BY o.hour_band;
