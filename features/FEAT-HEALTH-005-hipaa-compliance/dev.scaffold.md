# Development Scaffold: HIPAA Compliance

**Feature ID:** FEAT-HEALTH-005

---

## Backend Structure

```
backend/
├── main.py
├── models.py (AuditLog, AccessControl, EncryptionKey)
├── routes.py
├── audit_service.py
├── encryption_service.py
├── rbac_service.py
└── requirements.txt
```

## Database Schema

```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY,
    user_id UUID,
    action VARCHAR(100),
    resource_type VARCHAR(50),
    resource_id UUID,
    phi_accessed BOOLEAN,
    ip_address INET,
    timestamp TIMESTAMP,
    retention_until DATE
);

CREATE TABLE access_controls (
    id UUID PRIMARY KEY,
    user_id UUID,
    role VARCHAR(50),
    permissions JSONB,
    created_at TIMESTAMP
);

CREATE TABLE encryption_keys (
    id UUID PRIMARY KEY,
    key_id VARCHAR(255),
    algorithm VARCHAR(50),
    rotation_date DATE
);
```

## API Endpoints

```
POST   /api/audit/log
GET    /api/audit/logs
GET    /api/audit/compliance-report
POST   /api/access/check
GET    /api/encryption/rotate-keys
```
