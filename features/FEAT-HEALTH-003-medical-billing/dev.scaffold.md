# Development Scaffold: Medical Billing

**Feature ID:** FEAT-HEALTH-003

---

## Backend Structure

```
backend/
├── main.py
├── models.py (Invoice, Claim, Payment)
├── routes.py
├── billing_service.py
├── insurance_api.py
├── stripe_integration.py
└── requirements.txt
```

## Frontend Structure

```
frontend/
├── components/
│   ├── InvoiceList.jsx
│   ├── PaymentForm.jsx
│   ├── ClaimTracker.jsx
│   └── BillingDashboard.jsx
└── services/api.js
```

## Database Schema

```sql
CREATE TABLE invoices (
    id UUID PRIMARY KEY,
    patient_id UUID,
    amount DECIMAL(10,2),
    status VARCHAR(20),
    created_at TIMESTAMP
);

CREATE TABLE claims (
    id UUID PRIMARY KEY,
    invoice_id UUID,
    insurance_id UUID,
    icd_codes TEXT[],
    cpt_codes TEXT[],
    status VARCHAR(20)
);

CREATE TABLE payments (
    id UUID PRIMARY KEY,
    invoice_id UUID,
    amount DECIMAL(10,2),
    stripe_payment_id VARCHAR(255),
    status VARCHAR(20)
);
```

## API Endpoints

```
POST   /api/invoices
GET    /api/invoices
POST   /api/claims
GET    /api/claims/{id}/status
POST   /api/payments
```
