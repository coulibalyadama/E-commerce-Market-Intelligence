
{{ config(materialized='table') }}

WITH product_stats AS (

    SELECT
        source,
        product_id,
        title,
        category,
        currency,

        COUNT(*) AS observation_count,

        MIN(price) AS min_price,
        MAX(price) AS max_price,
        ROUND(AVG(price), 2) AS average_price,

        MIN(observed_at) AS first_observed_at,
        MAX(observed_at) AS last_observed_at

    FROM {{ ref('stg_product_observations') }}

    GROUP BY
        source,
        product_id,
        title,
        category,
        currency
),

price_changes AS (

    SELECT
        *,
        CASE
            WHEN min_price = 0 THEN NULL
            ELSE ROUND(
                ((max_price - min_price) / min_price) * 100,
                2
            )
        END AS price_variation_pct

    FROM product_stats
)

SELECT *
FROM price_changes