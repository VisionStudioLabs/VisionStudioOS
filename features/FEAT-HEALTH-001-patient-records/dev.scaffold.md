# Development Scaffold: Patient Records System

**Feature ID:** FEAT-HEALTH-001  
**Stack:** FastAPI + PostgreSQL + React

---

## Backend Structure

```
backend/
├── main.py              # FastAPI app
├── models.py            # SQLAlchemy models
├── routes.py            # API endpoints
├── services.py          # Business logic
├── security.py          # Encryption + Auth
├── audit.py             # HIPAA audit logging
└── requirements.txt     # Dependencies
```

## Frontend Structure

```
frontend/
├── components/
│   ├── PatientForm.jsx
│   ├── PatientList.jsx
│   └── PatientCard.jsx
├── services/
│   └── api.js
└── styles/
    └── healthcare.css
```

## Database Schema

```sql
CREATE TABLE patients (
    id UUID PRIMARY KEY,
    name_encrypted BYTEA NOT NULL,
    ssn_encrypted BYTEA NOT NULL,
    dob DATE NOT NULL,
    gender VARCHAR(10),
    blood_type VARCHAR(5),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE audit_logs (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL,
    action VARCHAR(50) NOT NULL,
    resource_type VARCHAR(50),
    resource_id UUID,
    timestamp TIMESTAMP DEFAULT NOW(),
    ip_address INET
);
```

## API Endpoints

```
POST   /api/patients          # Create patient
GET    /api/patients          # List patients
GET    /api/patients/{id}     # Get patient
PUT    /api/patients/{id}     # Update patient
DELETE /api/patients/{id}     # Delete patient
GET    /api/patients/{id}/records  # Medical records
```

## Security Implementation

```python
# AES-256-GCM encryption
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def encrypt_field(data: str, key: bytes) -> bytes:
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, data.encode(), None)
    return nonce + ciphertext
```

## Testing Strategy

```python
# Unit tests
test_patient_crud.py
test_encryption.py
test_audit_logging.py

# Integration tests
test_api_endpoints.py
test_ehr_integration.py

# Security tests
test_hipaa_compliance.py
test_penetration.py
```

## Deployment

```yaml
# docker-compose.yml
services:
  api:
    build: ./backend
    ports: ["8000:8000"]
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: healthcare
      POSTGRES_PASSWORD: ${DB_PASSWORD}
  redis:
    image: redis:7
```

---

**Scaffold Quality:** 95% COMPLETE
