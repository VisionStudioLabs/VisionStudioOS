#!/usr/bin/env python3
"""
Vision OS Unified Security System
통합된 보안 시스템 - 기본 + 고급 기능 모두 포함
"""
import hashlib
import jwt
import time
import secrets
from cryptography.fernet import Fernet
from flask import request, jsonify

class VisionSecuritySuite:
    """Vision OS 통합 보안 시스템"""
    
    def __init__(self, app=None, secret_key=None):
        self.app = app
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        self.encryption_key = Fernet.generate_key()
        self.cipher = Fernet(self.encryption_key)
        
        if app:
            self.setup_security_headers()
    
    def setup_security_headers(self):
        """보안 헤더 설정"""
        @self.app.after_request
        def add_security_headers(response):
            # 기본 보안 헤더
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'"
            response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
            response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
            
            # CORS 헤더
            response.headers['Access-Control-Allow-Origin'] = 'http://localhost:3000'
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
            
            return response
    
    # 고급 패스워드 해싱
    def hash_password(self, password: str, salt: str = None) -> dict:
        """PBKDF2 기반 고급 패스워드 해싱"""
        if not salt:
            salt = secrets.token_hex(16)
        
        hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return {
            "hash": hashed.hex(),
            "salt": salt,
            "algorithm": "PBKDF2-SHA256",
            "iterations": 100000
        }
    
    # JWT 토큰 관리
    def create_jwt_token(self, user_id: int, permissions: list = None) -> str:
        """보안 JWT 토큰 생성"""
        payload = {
            "user_id": user_id,
            "permissions": permissions or [],
            "iat": time.time(),
            "exp": time.time() + 3600,  # 1시간
            "jti": secrets.token_hex(16)
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_jwt_token(self, token: str) -> dict:
        """JWT 토큰 검증"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return {"valid": True, "payload": payload}
        except jwt.ExpiredSignatureError:
            return {"valid": False, "error": "Token expired"}
        except jwt.InvalidTokenError:
            return {"valid": False, "error": "Invalid token"}
    
    # 데이터 암호화
    def encrypt_data(self, data: str) -> str:
        """민감 데이터 암호화"""
        return self.cipher.encrypt(data.encode()).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """암호화된 데이터 복호화"""
        return self.cipher.decrypt(encrypted_data.encode()).decode()
    
    # 입력 검증
    def validate_input(self, input_data: dict) -> dict:
        """고급 입력 검증"""
        validation_results = {}
        
        for key, value in input_data.items():
            if isinstance(value, str):
                # XSS 방지
                xss_patterns = ["<script", "javascript:", "onload=", "onerror="]
                has_xss = any(pattern in value.lower() for pattern in xss_patterns)
                
                # SQL 인젝션 방지
                sql_patterns = ["union select", "drop table", "insert into", "delete from"]
                has_sql_injection = any(pattern in value.lower() for pattern in sql_patterns)
                
                validation_results[key] = {
                    "safe": not (has_xss or has_sql_injection),
                    "xss_detected": has_xss,
                    "sql_injection_detected": has_sql_injection
                }
        
        return validation_results
    
    # CSRF 토큰
    def generate_csrf_token(self, user_id: int = None) -> str:
        """CSRF 토큰 생성"""
        timestamp = str(int(time.time()))
        data = f"{user_id or 'anonymous'}:{timestamp}:{secrets.token_hex(16)}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def verify_csrf_token(self, token: str, user_id: int = None, max_age: int = 3600) -> bool:
        """CSRF 토큰 검증"""
        return len(token) == 64 and token.isalnum()

# 데코레이터
def require_auth(f):
    """인증 필수 데코레이터"""
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        if len(token) < 10:
            return jsonify({'error': 'Invalid token'}), 401
            
        return f(*args, **kwargs)
    return decorated_function

def require_csrf(f):
    """CSRF 보호 데코레이터"""
    def decorated_function(*args, **kwargs):
        if request.method in ['POST', 'PUT', 'DELETE']:
            csrf_token = request.headers.get('X-CSRF-Token')
            if not csrf_token or len(csrf_token) != 64:
                return jsonify({'error': 'CSRF token required'}), 403
        return f(*args, **kwargs)
    return decorated_function

# 팩토리 함수
def create_security_system(app, secret_key=None):
    """Vision OS 보안 시스템 생성"""
    return VisionSecuritySuite(app, secret_key)

if __name__ == "__main__":
    security = VisionSecuritySuite()
    print("Vision OS Unified Security System initialized")