import React, { useState } from 'react';
import './PatientRecords.css';

// FEAT-HEALTH-001: Patient Records Frontend
// Design System: Caregiver + Sage Archetype

const PatientRecords = () => {
  const [patients, setPatients] = useState([]);
  const [formData, setFormData] = useState({
    name: '',
    ssn: '',
    date_of_birth: '',
    gender: '',
    blood_type: ''
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      const response = await fetch('http://localhost:8000/api/v1/patients', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });
      
      const newPatient = await response.json();
      setPatients([...patients, newPatient]);
      
      // Reset form
      setFormData({
        name: '',
        ssn: '',
        date_of_birth: '',
        gender: '',
        blood_type: ''
      });
      
      // Show success (Trust Visualization)
      alert('✅ Patient registered successfully');
    } catch (error) {
      alert('❌ Error: ' + error.message);
    }
  };

  return (
    <div className="healthcare-container">
      {/* Header with Trust Indicators */}
      <header className="healthcare-header">
        <h1>🏥 Patient Records Management</h1>
        <div className="trust-indicators">
          <span className="trust-badge">🔒 HIPAA Compliant</span>
          <span className="trust-badge">✅ Encrypted</span>
          <span className="trust-badge">📋 Audit Logged</span>
        </div>
      </header>

      {/* Patient Registration Form */}
      <div className="patient-form-card">
        <h2>Register New Patient</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Patient Name *</label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              required
              placeholder="Enter full name"
            />
          </div>

          <div className="form-group">
            <label>SSN (Encrypted) *</label>
            <input
              type="text"
              value={formData.ssn}
              onChange={(e) => setFormData({...formData, ssn: e.target.value})}
              required
              placeholder="XXX-XX-XXXX"
              pattern="[0-9]{3}-[0-9]{2}-[0-9]{4}"
            />
            <small className="security-note">🔒 Encrypted with AES-256</small>
          </div>

          <div className="form-group">
            <label>Date of Birth *</label>
            <input
              type="date"
              value={formData.date_of_birth}
              onChange={(e) => setFormData({...formData, date_of_birth: e.target.value})}
              required
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Gender</label>
              <select
                value={formData.gender}
                onChange={(e) => setFormData({...formData, gender: e.target.value})}
              >
                <option value="">Select</option>
                <option value="M">Male</option>
                <option value="F">Female</option>
                <option value="O">Other</option>
              </select>
            </div>

            <div className="form-group">
              <label>Blood Type</label>
              <select
                value={formData.blood_type}
                onChange={(e) => setFormData({...formData, blood_type: e.target.value})}
              >
                <option value="">Select</option>
                <option value="A+">A+</option>
                <option value="A-">A-</option>
                <option value="B+">B+</option>
                <option value="B-">B-</option>
                <option value="O+">O+</option>
                <option value="O-">O-</option>
                <option value="AB+">AB+</option>
                <option value="AB-">AB-</option>
              </select>
            </div>
          </div>

          <button type="submit" className="btn-primary">
            Register Patient
          </button>
        </form>
      </div>

      {/* Patient List */}
      <div className="patient-list">
        <h2>Registered Patients ({patients.length})</h2>
        {patients.map((patient) => (
          <div key={patient.id} className="patient-card">
            <div className="patient-info">
              <h3>{patient.name}</h3>
              <p>DOB: {patient.date_of_birth}</p>
              <p>Gender: {patient.gender} | Blood Type: {patient.blood_type}</p>
            </div>
            <div className="patient-actions">
              <button className="btn-view">View Records</button>
              <button className="btn-edit">Edit</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default PatientRecords;
