-- Risk Management Database Schema

CREATE TABLE IF NOT EXISTS risk_limits (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    symbol VARCHAR(20),
    max_position_size NUMERIC(18, 8),
    max_order_size NUMERIC(18, 8),
    max_daily_loss NUMERIC(18, 2),
    max_leverage NUMERIC(5, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_risk_limits_user_id ON risk_limits(user_id);

CREATE TABLE IF NOT EXISTS risk_violations (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    violation_type VARCHAR(50),
    description VARCHAR(500),
    severity VARCHAR(20),
    order_id VARCHAR(36),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_risk_violations_user_id ON risk_violations(user_id);
CREATE INDEX idx_risk_violations_created_at ON risk_violations(created_at);

CREATE TABLE IF NOT EXISTS circuit_breakers (
    id VARCHAR(36) PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    trigger_type VARCHAR(50),
    threshold_value NUMERIC(18, 8),
    duration_seconds INTEGER,
    is_active BOOLEAN DEFAULT TRUE,
    triggered_at TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE INDEX idx_circuit_breakers_symbol ON circuit_breakers(symbol);

CREATE TABLE IF NOT EXISTS margin_requirements (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    symbol VARCHAR(20),
    initial_margin NUMERIC(18, 8),
    maintenance_margin NUMERIC(18, 8),
    current_margin NUMERIC(18, 8),
    margin_call_level NUMERIC(18, 8),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_margin_requirements_user_id ON margin_requirements(user_id);
