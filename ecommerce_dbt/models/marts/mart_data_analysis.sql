
{{ config(materialized='table') }}

SELECT
    source,
    category,
    currency,

    COUNT(*) AS product_count,

    SUM(observation_count) AS total_observations,

    ROUND(AVG(average_price), 2) AS average_product_price,

    MIN(min_price) AS lowest_price,

    MAX(max_price) AS highest_price,

    ROUND(AVG(price_variation_pct), 2)
        AS average_price_variation_pct,

    COUNT(
        CASE
            WHEN price_variation_pct > 10 THEN 1
        END
    ) AS products_with_high_price_variation

FROM {{ ref('int_product_metrics') }}

GROUP BY
    source,
    category,
    currency
