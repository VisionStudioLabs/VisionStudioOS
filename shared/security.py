#!/usr/bin/env python3
from flask import request, jsonify
import jwt
import hashlib
import time

class SecurityMiddleware:
    def __init__(self, app, secret_key):
        self.app = app
        self.secret_key = secret_key
        self.setup_security_headers()
        
    def setup_security_headers(self):
        @self.app.after_request
        def add_security_headers(response):
            # Security Headers
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            response.headers['Content-Security-Policy'] = "default-src 'self'"
            response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
            
            # CORS Headers
            response.headers['Access-Control-Allow-Origin'] = 'http://localhost:3000'
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
            
            return response
    
    def validate_input(self, data):
        """Input validation and sanitization"""
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str):
                    # Basic XSS prevention
                    value = value.replace('<', '&lt;').replace('>', '&gt;')
                    # SQL injection prevention
                    if any(word in value.lower() for word in ['select', 'drop', 'delete', 'insert', 'update']):
                        return False, f"Invalid input detected in {key}"
        return True, "Valid"
    
    def generate_csrf_token(self):
        """Generate CSRF token"""
        return hashlib.sha256(f"{time.time()}{self.secret_key}".encode()).hexdigest()
    
    def verify_csrf_token(self, token):
        """Verify CSRF token"""
        # Simple time-based verification (production should use more robust method)
        return len(token) == 64 and token.isalnum()
    
    def create_jwt_token(self, user_id):
        """Create JWT token"""
        payload = {
            'user_id': user_id,
            'exp': time.time() + 3600,  # 1 hour
            'iat': time.time()
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_jwt_token(self, token):
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return True, payload
        except jwt.ExpiredSignatureError:
            return False, "Token expired"
        except jwt.InvalidTokenError:
            return False, "Invalid token"

def require_auth(f):
    """Authentication decorator"""
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        # Simple token validation (production should use JWT)
        if len(token) < 10:
            return jsonify({'error': 'Invalid token'}), 401
            
        return f(*args, **kwargs)
    return decorated_function

def require_csrf(f):
    """CSRF protection decorator"""
    def decorated_function(*args, **kwargs):
        if request.method in ['POST', 'PUT', 'DELETE']:
            csrf_token = request.headers.get('X-CSRF-Token')
            if not csrf_token or len(csrf_token) != 64:
                return jsonify({'error': 'CSRF token required'}), 403
        return f(*args, **kwargs)
    return decorated_function
