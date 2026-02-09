"""
Order Management Exceptions
Phase 5.0.4: Order Management & Fulfillment
"""

class OrderError(Exception):
    """Base exception for order-related errors"""
    pass

class OrderNotFoundError(OrderError):
    """Raised when order is not found"""
    pass

class InvalidOrderStatusError(OrderError):
    """Raised when order status transition is invalid"""
    pass

class OrderValidationError(OrderError):
    """Raised when order data is invalid"""
    pass

class ShipmentError(OrderError):
    """Base exception for shipment-related errors"""
    pass

class ShipmentNotFoundError(ShipmentError):
    """Raised when shipment is not found"""
    pass

class InvalidShipmentStatusError(ShipmentError):
    """Raised when shipment status transition is invalid"""
    pass

class FulfillmentError(OrderError):
    """Raised when fulfillment process fails"""
    pass