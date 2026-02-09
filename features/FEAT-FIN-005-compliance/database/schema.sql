-- Regulatory Compliance Database Schema

CREATE TABLE IF NOT EXISTS audit_logs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id VARCHAR(36),
    details TEXT,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);

CREATE TABLE IF NOT EXISTS trade_reports (
    id VARCHAR(36) PRIMARY KEY,
    trade_id VARCHAR(36) NOT NULL,
    report_type VARCHAR(50),
    regulatory_body VARCHAR(100),
    report_data TEXT,
    submitted_at TIMESTAMP,
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_trade_reports_trade_id ON trade_reports(trade_id);

CREATE TABLE IF NOT EXISTS compliance_checks (
    id VARCHAR(36) PRIMARY KEY,
    check_type VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id VARCHAR(36),
    passed BOOLEAN,
    details TEXT,
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_compliance_checks_checked_at ON compliance_checks(checked_at);

CREATE TABLE IF NOT EXISTS regulatory_filings (
    id VARCHAR(36) PRIMARY KEY,
    filing_type VARCHAR(50) NOT NULL,
    regulatory_body VARCHAR(100),
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    filing_data TEXT,
    submitted_at TIMESTAMP,
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_regulatory_filings_status ON regulatory_filings(status);
