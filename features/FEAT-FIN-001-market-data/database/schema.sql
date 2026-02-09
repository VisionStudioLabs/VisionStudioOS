-- Market Data Database Schema
-- TimescaleDB optimized for high-frequency financial data

-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Instruments table
CREATE TABLE IF NOT EXISTS instruments (
    symbol VARCHAR(20) PRIMARY KEY,
    name VARCHAR(200),
    exchange VARCHAR(50),
    asset_type VARCHAR(20),
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_instruments_asset_type ON instruments(asset_type);
CREATE INDEX idx_instruments_exchange ON instruments(exchange);

-- Market ticks table (hypertable for time-series)
CREATE TABLE IF NOT EXISTS market_ticks (
    id VARCHAR(36) PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    bid_price NUMERIC(18, 8),
    ask_price NUMERIC(18, 8),
    last_price NUMERIC(18, 8),
    volume NUMERIC(18, 4),
    bid_size NUMERIC(18, 4),
    ask_size NUMERIC(18, 4)
);

-- Convert to hypertable for time-series optimization
SELECT create_hypertable('market_ticks', 'timestamp', if_not_exists => TRUE);

-- Create indexes for fast queries
CREATE INDEX idx_market_ticks_symbol ON market_ticks(symbol, timestamp DESC);
CREATE INDEX idx_market_ticks_timestamp ON market_ticks(timestamp DESC);

-- OHLCV table (hypertable)
CREATE TABLE IF NOT EXISTS ohlcv (
    id VARCHAR(36) PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    timeframe VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    open NUMERIC(18, 8),
    high NUMERIC(18, 8),
    low NUMERIC(18, 8),
    close NUMERIC(18, 8),
    volume NUMERIC(18, 4)
);

-- Convert to hypertable
SELECT create_hypertable('ohlcv', 'timestamp', if_not_exists => TRUE);

-- Create indexes
CREATE INDEX idx_ohlcv_symbol_timeframe ON ohlcv(symbol, timeframe, timestamp DESC);
CREATE INDEX idx_ohlcv_timestamp ON ohlcv(timestamp DESC);

-- Continuous aggregates for OHLCV generation
CREATE MATERIALIZED VIEW IF NOT EXISTS ohlcv_1m
WITH (timescaledb.continuous) AS
SELECT
    symbol,
    time_bucket('1 minute', timestamp) AS bucket,
    first(last_price, timestamp) AS open,
    max(last_price) AS high,
    min(last_price) AS low,
    last(last_price, timestamp) AS close,
    sum(volume) AS volume
FROM market_ticks
GROUP BY symbol, bucket;

-- Refresh policy for continuous aggregates
SELECT add_continuous_aggregate_policy('ohlcv_1m',
    start_offset => INTERVAL '1 hour',
    end_offset => INTERVAL '1 minute',
    schedule_interval => INTERVAL '1 minute',
    if_not_exists => TRUE);

-- Data retention policy (keep 90 days of tick data)
SELECT add_retention_policy('market_ticks', INTERVAL '90 days', if_not_exists => TRUE);

-- Compression policy for older data
SELECT add_compression_policy('market_ticks', INTERVAL '7 days', if_not_exists => TRUE);

-- Sample instruments
INSERT INTO instruments (symbol, name, exchange, asset_type) VALUES
    ('BTCUSD', 'Bitcoin/USD', 'Binance', 'crypto'),
    ('ETHUSD', 'Ethereum/USD', 'Binance', 'crypto'),
    ('AAPL', 'Apple Inc.', 'NASDAQ', 'stock'),
    ('GOOGL', 'Alphabet Inc.', 'NASDAQ', 'stock'),
    ('EURUSD', 'Euro/US Dollar', 'Forex', 'forex'),
    ('GBPUSD', 'British Pound/US Dollar', 'Forex', 'forex')
ON CONFLICT (symbol) DO NOTHING;

-- Performance optimization
ANALYZE instruments;
ANALYZE market_ticks;
ANALYZE ohlcv;
