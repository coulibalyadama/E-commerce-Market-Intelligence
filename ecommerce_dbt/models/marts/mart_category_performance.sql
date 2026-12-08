
{{ config(materialized='table') }}

SELECT
    source,
    category,
    currency,

    COUNT(*) AS observation_count,

    COUNT(DISTINCT product_id) AS unique_products,

    ROUND(AVG(price), 2) AS average_price,

    MIN(price) AS minimum_price,

    MAX(price) AS maximum_price

FROM {{ ref('stg_product_observations') }}

GROUP BY
    source,
    category,
    currency
