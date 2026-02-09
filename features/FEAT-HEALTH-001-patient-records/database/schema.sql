-- FEAT-HEALTH-001: Healthcare Database Schema
-- HIPAA Compliant with Encryption

-- Enable encryption extension
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Patients table (encrypted sensitive data)
CREATE TABLE patients (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    encrypted_name TEXT NOT NULL,
    encrypted_ssn TEXT NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(10),
    blood_type VARCHAR(5),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Medical records
CREATE TABLE medical_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID REFERENCES patients(id),
    provider_id UUID NOT NULL,
    record_type VARCHAR(50),
    encrypted_content TEXT,
    diagnosis_codes TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Access logs (HIPAA audit trail - 90 days retention)
CREATE TABLE access_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    patient_id UUID REFERENCES patients(id),
    action VARCHAR(50) NOT NULL,
    ip_address INET,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reason TEXT
);

-- EHR sync log
CREATE TABLE ehr_sync_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    patient_id UUID REFERENCES patients(id),
    external_system VARCHAR(100),
    sync_status VARCHAR(20),
    last_sync_at TIMESTAMP,
    error_message TEXT
);

-- Indexes for performance
CREATE INDEX idx_patients_dob ON patients(date_of_birth);
CREATE INDEX idx_medical_records_patient ON medical_records(patient_id);
CREATE INDEX idx_access_logs_patient ON access_logs(patient_id);
CREATE INDEX idx_access_logs_timestamp ON access_logs(timestamp);

-- Auto-delete old access logs (HIPAA 90-day retention)
CREATE OR REPLACE FUNCTION delete_old_access_logs()
RETURNS void AS $$
BEGIN
    DELETE FROM access_logs 
    WHERE timestamp < CURRENT_TIMESTAMP - INTERVAL '90 days';
END;
$$ LANGUAGE plpgsql;

-- Encryption functions
CREATE OR REPLACE FUNCTION encrypt_patient_data(data TEXT, key TEXT)
RETURNS TEXT AS $$
BEGIN
    RETURN encode(pgp_sym_encrypt(data, key), 'base64');
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION decrypt_patient_data(encrypted TEXT, key TEXT)
RETURNS TEXT AS $$
BEGIN
    RETURN pgp_sym_decrypt(decode(encrypted, 'base64'), key);
END;
$$ LANGUAGE plpgsql;

-- Sample data (encrypted)
-- INSERT INTO patients (encrypted_name, encrypted_ssn, date_of_birth, gender, blood_type)
-- VALUES (
--     encrypt_patient_data('John Doe', 'encryption_key'),
--     encrypt_patient_data('123-45-6789', 'encryption_key'),
--     '1980-01-01',
--     'M',
--     'O+'
-- );
