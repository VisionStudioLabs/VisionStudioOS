"""
User Authentication Service
Phase 5.0.5: User Authentication & Profiles
"""

import secrets
from datetime import datetime, timedelta
from typing import Optional, List
from uuid import UUID

import bcrypt
import jwt
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_

from .models import (
    User, UserProfile, UserAddress, PasswordResetToken, 
    EmailVerificationToken, UserAuthSession
)
from .exceptions import (
    AuthenticationError, UserNotFoundError, EmailAlreadyExistsError,
    InvalidTokenError, PasswordValidationError
)

class AuthService:
    def __init__(self, db: Session, secret_key: str = "your-secret-key"):
        self.db = db
        self.secret_key = secret_key
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
    
    def register_user(self, email: str, password: str, first_name: str, 
                     last_name: str, phone: Optional[str] = None) -> User:
        """Register new user"""
        # Check if user already exists
        existing_user = self.db.query(User).filter(User.email == email).first()
        if existing_user:
            raise EmailAlreadyExistsError("Email already registered")
        
        # Hash password
        password_hash = self._hash_password(password)
        
        # Create user
        user = User(
            email=email,
            password_hash=password_hash,
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )
        
        self.db.add(user)
        self.db.flush()
        
        # Create user profile
        profile = UserProfile(user_id=user.id)
        self.db.add(profile)
        
        self.db.commit()
        self.db.refresh(user)
        
        # Send verification email (would be implemented)
        self._create_email_verification_token(user.id)
        
        return user
    
    def authenticate_user(self, email: str, password: str, 
                         ip_address: Optional[str] = None,
                         user_agent: Optional[str] = None) -> tuple[User, str]:
        """Authenticate user and return user with access token"""
        user = self.db.query(User).filter(
            and_(User.email == email, User.is_active == True)
        ).first()
        
        if not user or not self._verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid email or password")
        
        # Update last login
        user.last_login = datetime.utcnow()
        
        # Create access token
        access_token = self._create_access_token(user.id)
        
        # Create session record
        token_data = jwt.decode(access_token, self.secret_key, algorithms=[self.algorithm])
        session = UserAuthSession(
            user_id=user.id,
            token_jti=token_data["jti"],
            expires_at=datetime.fromtimestamp(token_data["exp"]),
            ip_address=ip_address,
            user_agent=user_agent
        )
        self.db.add(session)
        
        self.db.commit()
        
        return user, access_token
    
    def get_current_user(self, token: str) -> Optional[User]:
        """Get current user from JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id = payload.get("sub")
            jti = payload.get("jti")
            
            if not user_id or not jti:
                return None
            
            # Check if session is revoked
            session = self.db.query(UserAuthSession).filter(
                and_(
                    UserAuthSession.token_jti == jti,
                    UserAuthSession.revoked_at.is_(None),
                    UserAuthSession.expires_at > datetime.utcnow()
                )
            ).first()
            
            if not session:
                return None
            
            # Get user
            user = self.db.query(User).filter(
                and_(User.id == user_id, User.is_active == True)
            ).first()
            
            return user
            
        except jwt.PyJWTError:
            return None
    
    def logout_user(self, token: str) -> bool:
        """Logout user by revoking token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            jti = payload.get("jti")
            
            if jti:
                session = self.db.query(UserAuthSession).filter(
                    UserAuthSession.token_jti == jti
                ).first()
                
                if session:
                    session.revoked_at = datetime.utcnow()
                    self.db.commit()
                    return True
            
            return False
            
        except jwt.PyJWTError:
            return False
    
    def change_password(self, user_id: UUID, current_password: str, 
                       new_password: str) -> bool:
        """Change user password"""
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise UserNotFoundError("User not found")
        
        if not self._verify_password(current_password, user.password_hash):
            raise PasswordValidationError("Current password is incorrect")
        
        # Update password
        user.password_hash = self._hash_password(new_password)
        
        # Revoke all existing sessions
        self.db.query(UserAuthSession).filter(
            and_(
                UserAuthSession.user_id == user_id,
                UserAuthSession.revoked_at.is_(None)
            )
        ).update({"revoked_at": datetime.utcnow()})
        
        self.db.commit()
        return True
    
    def request_password_reset(self, email: str) -> bool:
        """Request password reset"""
        user = self.db.query(User).filter(User.email == email).first()
        
        if not user:
            # Don't reveal if email exists
            return True
        
        # Create reset token
        token = secrets.token_urlsafe(32)
        reset_token = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )
        
        self.db.add(reset_token)
        self.db.commit()
        
        # Send reset email (would be implemented)
        # send_password_reset_email(user.email, token)
        
        return True
    
    def reset_password(self, token: str, new_password: str) -> bool:
        """Reset password with token"""
        reset_token = self.db.query(PasswordResetToken).filter(
            and_(
                PasswordResetToken.token == token,
                PasswordResetToken.expires_at > datetime.utcnow(),
                PasswordResetToken.used_at.is_(None)
            )
        ).first()
        
        if not reset_token:
            raise InvalidTokenError("Invalid or expired reset token")
        
        # Update password
        user = self.db.query(User).filter(User.id == reset_token.user_id).first()
        user.password_hash = self._hash_password(new_password)
        
        # Mark token as used
        reset_token.used_at = datetime.utcnow()
        
        # Revoke all sessions
        self.db.query(UserAuthSession).filter(
            and_(
                UserAuthSession.user_id == user.id,
                UserAuthSession.revoked_at.is_(None)
            )
        ).update({"revoked_at": datetime.utcnow()})
        
        self.db.commit()
        return True
    
    def verify_email(self, token: str) -> bool:
        """Verify email with token"""
        verification_token = self.db.query(EmailVerificationToken).filter(
            and_(
                EmailVerificationToken.token == token,
                EmailVerificationToken.expires_at > datetime.utcnow(),
                EmailVerificationToken.verified_at.is_(None)
            )
        ).first()
        
        if not verification_token:
            raise InvalidTokenError("Invalid or expired verification token")
        
        # Update user
        user = self.db.query(User).filter(User.id == verification_token.user_id).first()
        user.is_verified = True
        user.email_verified_at = datetime.utcnow()
        
        # Mark token as used
        verification_token.verified_at = datetime.utcnow()
        
        self.db.commit()
        return True
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def _create_access_token(self, user_id: UUID) -> str:
        """Create JWT access token"""
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        jti = secrets.token_urlsafe(32)
        
        payload = {
            "sub": str(user_id),
            "exp": expire,
            "iat": datetime.utcnow(),
            "jti": jti
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def _create_email_verification_token(self, user_id: UUID) -> str:
        """Create email verification token"""
        token = secrets.token_urlsafe(32)
        verification_token = EmailVerificationToken(
            user_id=user_id,
            token=token,
            expires_at=datetime.utcnow() + timedelta(days=7)
        )
        
        self.db.add(verification_token)
        self.db.commit()
        
        return token

class UserService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_with_profile(self, user_id: UUID) -> Optional[User]:
        """Get user with profile and addresses"""
        return self.db.query(User).options(
            joinedload(User.profile),
            joinedload(User.addresses)
        ).filter(User.id == user_id).first()
    
    def update_user_profile(self, user_id: UUID, profile_data: dict) -> User:
        """Update user profile"""
        user = self.db.query(User).options(joinedload(User.profile)).filter(
            User.id == user_id
        ).first()
        
        if not user:
            raise UserNotFoundError("User not found")
        
        # Update user fields
        user_fields = ['first_name', 'last_name', 'phone']
        for field in user_fields:
            if field in profile_data and profile_data[field] is not None:
                setattr(user, field, profile_data[field])
        
        # Update profile fields
        if user.profile:
            profile_fields = [
                'avatar_url', 'date_of_birth', 'gender', 'bio', 'website',
                'timezone', 'language', 'marketing_emails', 'order_notifications'
            ]
            for field in profile_fields:
                if field in profile_data and profile_data[field] is not None:
                    setattr(user.profile, field, profile_data[field])
        
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def add_user_address(self, user_id: UUID, address_data: dict) -> UserAddress:
        """Add user address"""
        address = UserAddress(user_id=user_id, **address_data)
        self.db.add(address)
        self.db.commit()
        self.db.refresh(address)
        
        return address
    
    def update_user_address(self, user_id: UUID, address_id: UUID, 
                           address_data: dict) -> UserAddress:
        """Update user address"""
        address = self.db.query(UserAddress).filter(
            and_(
                UserAddress.id == address_id,
                UserAddress.user_id == user_id
            )
        ).first()
        
        if not address:
            raise UserNotFoundError("Address not found")
        
        for field, value in address_data.items():
            if value is not None:
                setattr(address, field, value)
        
        self.db.commit()
        self.db.refresh(address)
        
        return address
    
    def delete_user_address(self, user_id: UUID, address_id: UUID) -> bool:
        """Delete user address"""
        address = self.db.query(UserAddress).filter(
            and_(
                UserAddress.id == address_id,
                UserAddress.user_id == user_id
            )
        ).first()
        
        if not address:
            return False
        
        self.db.delete(address)
        self.db.commit()
        
        return True
    
    def get_user_addresses(self, user_id: UUID, address_type: Optional[str] = None) -> List[UserAddress]:
        """Get user addresses"""
        query = self.db.query(UserAddress).filter(UserAddress.user_id == user_id)
        
        if address_type:
            query = query.filter(UserAddress.type == address_type)
        
        return query.order_by(UserAddress.is_default.desc(), UserAddress.created_at.desc()).all()