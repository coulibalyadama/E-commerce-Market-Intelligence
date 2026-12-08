
SELECT
    id,
    source,
    product_id,
    title,
    COALESCE(category, 'unknown') AS category,
    price,
    currency,
    record_type,
    observed_at,
    run_id

FROM {{ source('postgres', 'product_observations') }}

WHERE
    price >= 0
    AND product_id IS NOT NULL
    AND source = 'ebay'