"""
Order Management API Routes
Phase 5.0.4: Order Management & Fulfillment
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .models import (
    OrderCreate, OrderResponse, OrderUpdate,
    ShipmentCreate, ShipmentResponse
)
from .services import OrderService
from .exceptions import OrderNotFoundError, InvalidOrderStatusError, ShipmentError
from .database import get_db

router = APIRouter(prefix="/api/orders", tags=["orders"])

def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(db)

def get_current_user_id() -> UUID:
    """Mock function to get current user ID - replace with actual auth"""
    return UUID("550e8400-e29b-41d4-a716-446655440000")

# Order Management

@router.post("/", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    user_id: UUID = Depends(get_current_user_id),
    order_service: OrderService = Depends(get_order_service)
):
    """Create new order from cart"""
    try:
        # Convert Pydantic models to dicts
        shipping_address = order_data.shipping_address.dict()
        billing_address = order_data.billing_address.dict() if order_data.billing_address else None
        
        order = order_service.create_order_from_cart(
            user_id=user_id,
            cart_id=order_data.cart_id,
            shipping_address=shipping_address,
            billing_address=billing_address,
            payment_intent_id=order_data.payment_intent_id,
            customer_email=order_data.customer_email,
            customer_phone=order_data.customer_phone,
            shipping_method=order_data.shipping_method,
            notes=order_data.notes
        )
        
        return OrderResponse.from_orm(order)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    status: Optional[str] = Query(None, description="Filter by order status"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user_id: UUID = Depends(get_current_user_id),
    order_service: OrderService = Depends(get_order_service)
):
    """Get user's orders"""
    try:
        orders = order_service.get_orders(
            user_id=user_id,
            status=status,
            limit=limit,
            offset=offset
        )
        
        return [OrderResponse.from_orm(order) for order in orders]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    order_service: OrderService = Depends(get_order_service)
):
    """Get specific order"""
    try:
        order = order_service.get_order(order_id, user_id)
        
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        return OrderResponse.from_orm(order)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: UUID,
    order_update: OrderUpdate,
    user_id: UUID = Depends(get_current_user_id),
    order_service: OrderService = Depends(get_order_service)
):
    """Update order"""
    try:
        # Check if order exists and belongs to user
        order = order_service.get_order(order_id, user_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # Update status if provided
        if order_update.status:
            order = order_service.update_order_status(
                order_id=order_id,
                new_status=order_update.status,
                notes=order_update.notes,
                updated_by=user_id
            )
        
        return OrderResponse.from_orm(order)
    
    except OrderNotFoundError:
        raise HTTPException(status_code=404, detail="Order not found")
    except InvalidOrderStatusError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: UUID,
    reason: Optional[str] = None,
    user_id: UUID = Depends(get_current_user_id),
    order_service: OrderService = Depends(get_order_service)
):
    """Cancel order"""
    try:
        # Check if order exists and belongs to user
        order = order_service.get_order(order_id, user_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        cancelled_order = order_service.cancel_order(
            order_id=order_id,
            reason=reason,
            cancelled_by=user_id
        )
        
        return {"message": "Order cancelled successfully", "order_id": cancelled_order.id}
    
    except OrderNotFoundError:
        raise HTTPException(status_code=404, detail="Order not found")
    except InvalidOrderStatusError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Shipment Management

@router.post("/{order_id}/shipments", response_model=ShipmentResponse)
async def create_shipment(
    order_id: UUID,
    shipment_data: ShipmentCreate,
    order_service: OrderService = Depends(get_order_service)
):
    """Create shipment for order"""
    try:
        shipment = order_service.create_shipment(
            order_id=order_id,
            carrier=shipment_data.carrier,
            service_type=shipment_data.service_type,
            item_quantities=shipment_data.item_quantities,
            tracking_number=shipment_data.tracking_number
        )
        
        return ShipmentResponse.from_orm(shipment)
    
    except OrderNotFoundError:
        raise HTTPException(status_code=404, detail="Order not found")
    except InvalidOrderStatusError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/shipments/{shipment_id}")
async def update_shipment(
    shipment_id: UUID,
    status: str,
    tracking_number: Optional[str] = None,
    order_service: OrderService = Depends(get_order_service)
):
    """Update shipment status"""
    try:
        shipment = order_service.update_shipment_status(
            shipment_id=shipment_id,
            new_status=status,
            tracking_number=tracking_number
        )
        
        return {"message": "Shipment updated successfully", "shipment_id": shipment.id}
    
    except ShipmentError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Analytics

@router.get("/analytics/summary")
async def get_order_analytics(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    user_id: UUID = Depends(get_current_user_id),
    order_service: OrderService = Depends(get_order_service)
):
    """Get order analytics"""
    try:
        analytics = order_service.get_order_analytics(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return analytics
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Admin endpoints (would require admin authentication)

@router.get("/admin/all", response_model=List[OrderResponse])
async def get_all_orders_admin(
    status: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    order_service: OrderService = Depends(get_order_service)
):
    """Get all orders (admin only)"""
    try:
        orders = order_service.get_orders(
            user_id=None,  # No user filter for admin
            status=status,
            limit=limit,
            offset=offset
        )
        
        return [OrderResponse.from_orm(order) for order in orders]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/admin/{order_id}/status")
async def update_order_status_admin(
    order_id: UUID,
    status: str,
    notes: Optional[str] = None,
    order_service: OrderService = Depends(get_order_service)
):
    """Update order status (admin only)"""
    try:
        order = order_service.update_order_status(
            order_id=order_id,
            new_status=status,
            notes=notes,
            updated_by=None  # Admin user ID would go here
        )
        
        return {"message": "Order status updated", "order_id": order.id, "new_status": order.status}
    
    except OrderNotFoundError:
        raise HTTPException(status_code=404, detail="Order not found")
    except InvalidOrderStatusError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))