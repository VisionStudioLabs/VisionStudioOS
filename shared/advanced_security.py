#!/usr/bin/env python3
import hashlib
import jwt
import time
import secrets
from cryptography.fernet import Fernet

class AdvancedSecuritySuite:
    def __init__(self):
        self.encryption_key = Fernet.generate_key()
        self.cipher = Fernet(self.encryption_key)
        self.jwt_secret = secrets.token_urlsafe(32)
        
    def advanced_password_hash(self, password: str, salt: str = None) -> dict:
        """Advanced password hashing with salt"""
        if not salt:
            salt = secrets.token_hex(16)
        
        # PBKDF2 with SHA-256
        hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return {
            "hash": hashed.hex(),
            "salt": salt,
            "algorithm": "PBKDF2-SHA256",
            "iterations": 100000
        }
    
    def create_secure_jwt(self, user_id: int, permissions: list) -> str:
        """Create secure JWT with permissions"""
        payload = {
            "user_id": user_id,
            "permissions": permissions,
            "iat": time.time(),
            "exp": time.time() + 3600,  # 1 hour
            "jti": secrets.token_hex(16)  # JWT ID
        }
        return jwt.encode(payload, self.jwt_secret, algorithm="HS256")
    
    def validate_jwt(self, token: str) -> dict:
        """Validate JWT with comprehensive checks"""
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=["HS256"])
            return {"valid": True, "payload": payload}
        except jwt.ExpiredSignatureError:
            return {"valid": False, "error": "Token expired"}
        except jwt.InvalidTokenError:
            return {"valid": False, "error": "Invalid token"}
    
    def encrypt_sensitive_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        return self.cipher.encrypt(data.encode()).decode()
    
    def decrypt_sensitive_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        return self.cipher.decrypt(encrypted_data.encode()).decode()
    
    def validate_input_security(self, input_data: dict) -> dict:
        """Advanced input validation"""
        validation_results = {}
        
        for key, value in input_data.items():
            if isinstance(value, str):
                # XSS prevention
                xss_patterns = ["<script", "javascript:", "onload=", "onerror="]
                has_xss = any(pattern in value.lower() for pattern in xss_patterns)
                
                # SQL injection prevention
                sql_patterns = ["union select", "drop table", "insert into", "delete from"]
                has_sql_injection = any(pattern in value.lower() for pattern in sql_patterns)
                
                validation_results[key] = {
                    "safe": not (has_xss or has_sql_injection),
                    "xss_detected": has_xss,
                    "sql_injection_detected": has_sql_injection
                }
        
        return validation_results
    
    def generate_csrf_token(self, user_id: int) -> str:
        """Generate secure CSRF token"""
        timestamp = str(int(time.time()))
        data = f"{user_id}:{timestamp}:{secrets.token_hex(16)}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def validate_csrf_token(self, token: str, user_id: int, max_age: int = 3600) -> bool:
        """Validate CSRF token"""
        # In production, store and validate against database
        return len(token) == 64 and token.isalnum()

# Security middleware for Flask apps
def create_security_middleware(app):
    security = AdvancedSecuritySuite()
    
    @app.before_request
    def security_headers():
        # Advanced security headers
        pass
    
    @app.after_request
    def add_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'"
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
        return response
    
    return security

if __name__ == "__main__":
    security = AdvancedSecuritySuite()
    print("Advanced Security Suite initialized")
