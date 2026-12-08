
CREATE TABLE product_observations (
    id BIGSERIAL PRIMARY KEY,

    source VARCHAR(255) NOT NULL,
    product_id VARCHAR(255) NOT NULL,

    title TEXT NOT NULL,
    category VARCHAR(255),

    price NUMERIC(12, 2) NOT NULL,
    currency VARCHAR(10) NOT NULL,

    record_type VARCHAR(50),
    observed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    run_id VARCHAR(50)
);

CREATE INDEX idx_product_source
ON product_observations(source);

CREATE INDEX idx_product_category
ON product_observations(category);

CREATE INDEX idx_product_observed_at
ON product_observations(observed_at);
