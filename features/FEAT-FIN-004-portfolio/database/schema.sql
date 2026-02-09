-- Portfolio Management Database Schema

CREATE TABLE IF NOT EXISTS portfolios (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL UNIQUE,
    total_value NUMERIC(18, 2) DEFAULT 0,
    cash_balance NUMERIC(18, 2) DEFAULT 0,
    invested_value NUMERIC(18, 2) DEFAULT 0,
    total_pnl NUMERIC(18, 2) DEFAULT 0,
    daily_pnl NUMERIC(18, 2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_portfolios_user_id ON portfolios(user_id);

CREATE TABLE IF NOT EXISTS portfolio_positions (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    quantity NUMERIC(18, 8) DEFAULT 0,
    average_price NUMERIC(18, 8) DEFAULT 0,
    current_price NUMERIC(18, 8) DEFAULT 0,
    market_value NUMERIC(18, 2) DEFAULT 0,
    unrealized_pnl NUMERIC(18, 2) DEFAULT 0,
    realized_pnl NUMERIC(18, 2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, symbol)
);

CREATE INDEX idx_portfolio_positions_user_id ON portfolio_positions(user_id);

CREATE TABLE IF NOT EXISTS performance_metrics (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    date TIMESTAMP NOT NULL,
    portfolio_value NUMERIC(18, 2),
    daily_return NUMERIC(10, 6),
    cumulative_return NUMERIC(10, 6),
    sharpe_ratio NUMERIC(10, 4),
    max_drawdown NUMERIC(10, 6)
);

CREATE INDEX idx_performance_metrics_user_id ON performance_metrics(user_id);
CREATE INDEX idx_performance_metrics_date ON performance_metrics(date);
