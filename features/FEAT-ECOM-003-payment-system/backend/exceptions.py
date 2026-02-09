"""
Payment System Exceptions
Phase 5.0.3: Payment Processing (Stripe Integration)
"""

class PaymentError(Exception):
    """Base exception for payment-related errors"""
    pass

class StripeError(PaymentError):
    """Raised when Stripe API returns an error"""
    pass

class PaymentMethodNotFoundError(PaymentError):
    """Raised when payment method is not found"""
    pass

class PaymentIntentNotFoundError(PaymentError):
    """Raised when payment intent is not found"""
    pass

class InsufficientFundsError(PaymentError):
    """Raised when payment fails due to insufficient funds"""
    pass

class PaymentDeclinedError(PaymentError):
    """Raised when payment is declined"""
    pass

class RefundError(PaymentError):
    """Raised when refund operation fails"""
    pass

class WebhookError(PaymentError):
    """Raised when webhook processing fails"""
    pass