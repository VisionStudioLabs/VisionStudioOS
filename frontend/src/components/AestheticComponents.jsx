// Vision OS 5.0 Aesthetic Component Library
import React from 'react';

export const AestheticCard = ({ 
  children, 
  className = '', 
  hover = true,
  glow = false,
  ...props 
}) => {
  return (
    <div 
      className={`aesthetic-card ${hover ? 'hover-effect' : ''} ${glow ? 'glow-effect' : ''} ${className}`}
      {...props}
    >
      {children}
    </div>
  );
};

export const AestheticButton = ({ 
  children, 
  variant = 'primary', 
  size = 'md',
  loading = false,
  icon = null,
  ...props 
}) => {
  return (
    <button
      className={`aesthetic-button aesthetic-button-${variant} aesthetic-button-${size}`}
      disabled={loading}
      {...props}
    >
      {loading && <div className="aesthetic-spinner" />}
      {icon && <span className="aesthetic-button-icon">{icon}</span>}
      <span>{children}</span>
    </button>
  );
};

export const AestheticInput = ({ 
  label, 
  error, 
  success,
  icon,
  ...props 
}) => {
  return (
    <div className="aesthetic-input-group">
      {label && (
        <label className="aesthetic-label">
          {label}
        </label>
      )}
      <div className="aesthetic-input-wrapper">
        {icon && <span className="aesthetic-input-icon">{icon}</span>}
        <input
          className={`aesthetic-input ${error ? 'error' : ''} ${success ? 'success' : ''}`}
          {...props}
        />
      </div>
      {error && <div className="aesthetic-error">{error}</div>}
      {success && <div className="aesthetic-success">{success}</div>}
    </div>
  );
};

export const AestheticGradientText = ({ children, gradient = 'primary' }) => {
  const gradients = {
    primary: 'linear-gradient(135deg, var(--primary-color), var(--accent-color))',
    success: 'linear-gradient(135deg, var(--success-color), var(--primary-color))',
    rainbow: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  };
  
  return (
    <span 
      className="aesthetic-gradient-text"
      style={{ 
        background: gradients[gradient],
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
        backgroundClip: 'text'
      }}
    >
      {children}
    </span>
  );
};

export const AestheticFloatingElement = ({ children, delay = 0 }) => {
  return (
    <div 
      className="aesthetic-floating"
      style={{ animationDelay: `${delay}s` }}
    >
      {children}
    </div>
  );
};
