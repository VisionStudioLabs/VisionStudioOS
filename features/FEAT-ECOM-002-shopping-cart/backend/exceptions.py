"""
Shopping Cart Exceptions
Phase 5.0.2: Shopping Cart & Session Management
"""

class CartError(Exception):
    """Base exception for cart-related errors"""
    pass

class CartNotFoundError(CartError):
    """Raised when cart or cart item is not found"""
    pass

class ProductNotFoundError(CartError):
    """Raised when product is not found"""
    pass

class InsufficientStockError(CartError):
    """Raised when requested quantity exceeds available stock"""
    pass

class InvalidQuantityError(CartError):
    """Raised when quantity is invalid (e.g., negative or too large)"""
    pass

class SessionExpiredError(Exception):
    """Raised when session has expired"""
    pass

class InvalidSessionError(Exception):
    """Raised when session is invalid or not found"""
    pass