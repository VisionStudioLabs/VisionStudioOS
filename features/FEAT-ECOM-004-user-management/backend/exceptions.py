"""
User Authentication Exceptions
Phase 5.0.5: User Authentication & Profiles
"""

class AuthError(Exception):
    """Base exception for authentication-related errors"""
    pass

class AuthenticationError(AuthError):
    """Raised when authentication fails"""
    pass

class UserNotFoundError(AuthError):
    """Raised when user is not found"""
    pass

class EmailAlreadyExistsError(AuthError):
    """Raised when email is already registered"""
    pass

class InvalidTokenError(AuthError):
    """Raised when token is invalid or expired"""
    pass

class PasswordValidationError(AuthError):
    """Raised when password validation fails"""
    pass

class EmailNotVerifiedError(AuthError):
    """Raised when email is not verified"""
    pass

class InsufficientPermissionsError(AuthError):
    """Raised when user lacks required permissions"""
    pass