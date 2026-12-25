
-- Q1: Total delivered orders
SELECT COUNT(*) AS total_delivered_orders
FROM orders;

-- Q3: Night order share since launch
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN hour_band = 'Night'
        THEN 1 ELSE 0 END) AS night_orders,
    ROUND(
        100.0 * SUM(CASE WHEN hour_band = 'Night'
        THEN 1 ELSE 0 END) / COUNT(*), 2
    ) AS night_order_share_pct
FROM orders
WHERE since_launch = 1;

-- Q4: Average order value
SELECT
    hour_band,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE since_launch = 1
GROUP BY hour_band;

-- Q5: On-time delivery percentage
SELECT
    hour_band,
    COUNT(*) AS total_orders,
    SUM(on_time) AS on_time_orders,
    ROUND(100.0 * AVG(on_time), 2)
        AS on_time_percentage
FROM orders
WHERE since_launch = 1
GROUP BY hour_band;

-- Q8: Night repeat rate
WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE since_launch = 1
      AND hour_band = 'Night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,
    SUM(CASE WHEN night_orders >= 2
        THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_orders >= 2
        THEN 1 ELSE 0 END) / COUNT(*), 2
    ) AS night_repeat_rate_pct
FROM customer_night_orders;
