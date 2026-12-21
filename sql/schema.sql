-- Optional PostgreSQL landing table. Preserve source files separately for lineage.
CREATE TABLE IF NOT EXISTS market_prices (
    record_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    observation_date DATE,
    state TEXT,
    district TEXT,
    market TEXT NOT NULL,
    commodity TEXT NOT NULL,
    min_price NUMERIC(14, 2),
    max_price NUMERIC(14, 2),
    modal_price NUMERIC(14, 2) NOT NULL CHECK (modal_price >= 0),
    arrival NUMERIC(16, 3),
    price_unit TEXT,
    source_name TEXT,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_market_prices_crop_date
    ON market_prices (commodity, observation_date);
CREATE INDEX IF NOT EXISTS idx_market_prices_location
    ON market_prices (state, district, market);
