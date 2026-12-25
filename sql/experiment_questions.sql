
-- Q12: Free delivery experiment

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders,
        SUM(gmv) AS night_gmv
    FROM orders
    WHERE since_launch = 1
      AND hour_band = 'Night'
    GROUP BY customer_id
),

group_metrics AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,

        SUM(
            CASE
                WHEN COALESCE(o.night_orders, 0) > 0
                THEN 1 ELSE 0
            END
        ) AS active_users,

        SUM(COALESCE(o.night_orders, 0))
            AS total_night_orders,

        SUM(COALESCE(o.night_gmv, 0))
            AS total_night_gmv,

        1.0 * SUM(COALESCE(o.night_orders, 0))
            / COUNT(*) AS orders_per_user

    FROM experiment_assignment e

    LEFT JOIN customer_orders o
        ON e.customer_id = o.customer_id

    GROUP BY e.experiment_group
)

SELECT
    experiment_group,
    assigned_users,
    active_users,
    total_night_orders,

    ROUND(
        100.0 * active_users / assigned_users, 2
    ) AS conversion_rate_pct,

    ROUND(orders_per_user, 4)
        AS night_orders_per_user,

    ROUND(
        total_night_gmv /
        NULLIF(total_night_orders, 0), 2
    ) AS average_order_value,

    CASE
        WHEN experiment_group = 'free_delivery'
        THEN ROUND(
            100.0 * (
                orders_per_user /
                NULLIF(
                    (
                        SELECT orders_per_user
                        FROM group_metrics
                        WHERE experiment_group = 'control'
                    ), 0
                ) - 1
            ), 2
        )
        ELSE 0
    END AS lift_pct

FROM group_metrics

ORDER BY experiment_group;
