"""
User Authentication API Routes
Phase 5.0.5: User Authentication & Profiles
"""

from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from .models import (
    UserRegister, UserLogin, UserResponse, TokenResponse,
    UserProfileUpdate, UserWithProfile, UserAddressCreate,
    UserAddressResponse, PasswordChange, PasswordReset,
    PasswordResetConfirm
)
from .services import AuthService, UserService
from .exceptions import (
    AuthenticationError, UserNotFoundError, EmailAlreadyExistsError,
    InvalidTokenError, PasswordValidationError
)
from .database import get_db

router = APIRouter(prefix="/api/auth", tags=["authentication"])
user_router = APIRouter(prefix="/api/users", tags=["users"])

security = HTTPBearer()

def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)

def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Get current authenticated user"""
    user = auth_service.get_current_user(credentials.credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

def get_current_active_user(current_user = Depends(get_current_user)):
    """Get current active user"""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Authentication Routes

@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserRegister,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Register new user"""
    try:
        user = auth_service.register_user(
            email=user_data.email,
            password=user_data.password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone=user_data.phone
        )
        
        return UserResponse.from_orm(user)
    
    except EmailAlreadyExistsError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/login", response_model=TokenResponse)
async def login(
    user_data: UserLogin,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Login user"""
    try:
        user, access_token = auth_service.authenticate_user(
            email=user_data.email,
            password=user_data.password,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent")
        )
        
        return TokenResponse(
            access_token=access_token,
            expires_in=auth_service.access_token_expire_minutes * 60,
            user=UserResponse.from_orm(user)
        )
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Logout user"""
    success = auth_service.logout_user(credentials.credentials)
    return {"message": "Logged out successfully", "success": success}

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user = Depends(get_current_active_user)):
    """Get current user information"""
    return UserResponse.from_orm(current_user)

@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Change user password"""
    try:
        success = auth_service.change_password(
            user_id=current_user.id,
            current_password=password_data.current_password,
            new_password=password_data.new_password
        )
        
        return {"message": "Password changed successfully", "success": success}
    
    except (UserNotFoundError, PasswordValidationError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/password-reset")
async def request_password_reset(
    reset_data: PasswordReset,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Request password reset"""
    success = auth_service.request_password_reset(reset_data.email)
    return {"message": "Password reset email sent if account exists", "success": success}

@router.post("/password-reset/confirm")
async def confirm_password_reset(
    reset_data: PasswordResetConfirm,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Confirm password reset"""
    try:
        success = auth_service.reset_password(reset_data.token, reset_data.new_password)
        return {"message": "Password reset successfully", "success": success}
    
    except InvalidTokenError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify-email/{token}")
async def verify_email(
    token: str,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Verify email address"""
    try:
        success = auth_service.verify_email(token)
        return {"message": "Email verified successfully", "success": success}
    
    except InvalidTokenError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# User Profile Routes

@user_router.get("/profile", response_model=UserWithProfile)
async def get_user_profile(
    current_user = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """Get user profile with addresses"""
    user = user_service.get_user_with_profile(current_user.id)
    return UserWithProfile.from_orm(user)

@user_router.patch("/profile", response_model=UserWithProfile)
async def update_user_profile(
    profile_data: UserProfileUpdate,
    current_user = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """Update user profile"""
    try:
        user = user_service.update_user_profile(
            user_id=current_user.id,
            profile_data=profile_data.dict(exclude_unset=True)
        )
        
        return UserWithProfile.from_orm(user)
    
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Address Management Routes

@user_router.get("/addresses", response_model=List[UserAddressResponse])
async def get_user_addresses(
    address_type: Optional[str] = None,
    current_user = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """Get user addresses"""
    addresses = user_service.get_user_addresses(current_user.id, address_type)
    return [UserAddressResponse.from_orm(addr) for addr in addresses]

@user_router.post("/addresses", response_model=UserAddressResponse)
async def add_user_address(
    address_data: UserAddressCreate,
    current_user = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """Add user address"""
    try:
        address = user_service.add_user_address(
            user_id=current_user.id,
            address_data=address_data.dict()
        )
        
        return UserAddressResponse.from_orm(address)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@user_router.patch("/addresses/{address_id}", response_model=UserAddressResponse)
async def update_user_address(
    address_id: UUID,
    address_data: UserAddressCreate,
    current_user = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """Update user address"""
    try:
        address = user_service.update_user_address(
            user_id=current_user.id,
            address_id=address_id,
            address_data=address_data.dict(exclude_unset=True)
        )
        
        return UserAddressResponse.from_orm(address)
    
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@user_router.delete("/addresses/{address_id}")
async def delete_user_address(
    address_id: UUID,
    current_user = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service)
):
    """Delete user address"""
    success = user_service.delete_user_address(current_user.id, address_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Address not found")
    
    return {"message": "Address deleted successfully", "success": success}

# Demo/Test Routes

@router.post("/demo-login", response_model=TokenResponse)
async def demo_login(
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Demo login with test user"""
    try:
        user, access_token = auth_service.authenticate_user(
            email="demo@example.com",
            password="password123",
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent")
        )
        
        return TokenResponse(
            access_token=access_token,
            expires_in=auth_service.access_token_expire_minutes * 60,
            user=UserResponse.from_orm(user)
        )
    
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))