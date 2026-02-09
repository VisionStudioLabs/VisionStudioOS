// Vision OS 5.0 React Component Library
import React from 'react';

export const Button = ({ 
  children, 
  variant = 'primary', 
  size = 'md', 
  loading = false, 
  disabled = false,
  onClick,
  ...props 
}) => {
  const baseClasses = 'btn';
  const variantClasses = {
    primary: 'btn-primary',
    secondary: 'btn-secondary',
    outline: 'btn-outline'
  };
  
  return (
    <button
      className={`${baseClasses} ${variantClasses[variant]} ${loading ? 'loading' : ''}`}
      disabled={disabled || loading}
      onClick={onClick}
      {...props}
    >
      {loading ? 'Loading...' : children}
    </button>
  );
};

export const Card = ({ children, className = '', ...props }) => {
  return (
    <div className={`card ${className}`} {...props}>
      {children}
    </div>
  );
};

export const Input = ({ 
  label, 
  error, 
  required = false, 
  type = 'text',
  ...props 
}) => {
  return (
    <div className="form-group">
      {label && (
        <label className="form-label">
          {label}
          {required && <span className="text-error">*</span>}
        </label>
      )}
      <input
        type={type}
        className={`form-input ${error ? 'form-input-error' : ''}`}
        aria-invalid={error ? 'true' : 'false'}
        aria-describedby={error ? `${props.id}-error` : undefined}
        {...props}
      />
      {error && (
        <div id={`${props.id}-error`} className="form-error" role="alert">
          {error}
        </div>
      )}
    </div>
  );
};

export const LoadingSpinner = ({ size = 'md' }) => {
  return (
    <div className={`spinner spinner-${size}`} role="status" aria-label="Loading">
      <span className="sr-only">Loading...</span>
    </div>
  );
};
