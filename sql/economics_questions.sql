
-- Q6: Day vs Night contribution margin

WITH order_summary AS (
    SELECT
        hour_band,
        COUNT(*) AS total_orders,
        SUM(contribution_margin) AS margin
    FROM final_orders_economics
    GROUP BY hour_band
),
unused_cost AS (
    SELECT COALESCE(SUM(store_cost), 0) AS cost
    FROM store_nights
    WHERE night_orders = 0
)
SELECT
    hour_band,
    total_orders,
    ROUND(
        margin - CASE
            WHEN hour_band = 'Night'
            THEN unused_cost.cost
            ELSE 0
        END, 2
    ) AS contribution_margin,
    ROUND(
        (margin - CASE
            WHEN hour_band = 'Night'
            THEN unused_cost.cost
            ELSE 0
        END) / total_orders, 2
    ) AS margin_per_order
FROM order_summary
CROSS JOIN unused_cost;

-- Q7: City-wise night profitability

WITH city_orders AS (
    SELECT
        city,
        COUNT(*) AS total_orders,
        SUM(contribution_margin) AS margin
    FROM final_orders_economics
    WHERE hour_band = 'Night'
    GROUP BY city
),
unused_cost AS (
    SELECT
        city,
        SUM(store_cost) AS cost
    FROM store_nights
    WHERE night_orders = 0
    GROUP BY city
)
SELECT
    c.city,
    c.total_orders,
    ROUND(
        c.margin - COALESCE(u.cost, 0), 2
    ) AS contribution_margin,
    ROUND(
        (c.margin - COALESCE(u.cost, 0))
        / c.total_orders, 2
    ) AS margin_per_order
FROM city_orders c
LEFT JOIN unused_cost u
    ON c.city = u.city
ORDER BY margin_per_order ASC;
