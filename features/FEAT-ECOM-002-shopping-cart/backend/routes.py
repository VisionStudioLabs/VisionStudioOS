"""
Shopping Cart API Routes
Phase 5.0.2: Shopping Cart & Session Management
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from .models import CartItemCreate, CartItemUpdate, CartResponse, SessionResponse
from .services import CartService, SessionService
from .exceptions import CartNotFoundError, ProductNotFoundError, InsufficientStockError
from .database import get_db

router = APIRouter(prefix="/api/cart", tags=["cart"])
session_router = APIRouter(prefix="/api/session", tags=["session"])

def get_cart_service(db: Session = Depends(get_db)) -> CartService:
    return CartService(db)

def get_session_service(db: Session = Depends(get_db)) -> SessionService:
    return SessionService(db)

def get_current_session(request: Request, session_service: SessionService = Depends(get_session_service)):
    """Get current session from cookie or create new one"""
    session_id = request.cookies.get("session_id")
    
    if session_id:
        session = session_service.get_session(session_id)
        if session:
            session_service.update_session_activity(session_id)
            return session
    
    # Create new session
    ip_address = request.client.host
    user_agent = request.headers.get("user-agent")
    return session_service.create_session(ip_address=ip_address, user_agent=user_agent)

@router.get("/", response_model=CartResponse)
async def get_cart(
    user_id: Optional[UUID] = None,
    session: object = Depends(get_current_session),
    cart_service: CartService = Depends(get_cart_service)
):
    """Get current user's cart"""
    try:
        # Use user_id if provided (authenticated user), otherwise use session
        if user_id:
            cart = cart_service.get_or_create_cart(user_id=user_id)
        else:
            cart = cart_service.get_or_create_cart(session_id=session.session_id)
        
        cart_response = cart_service.get_cart_with_items(cart.id)
        if not cart_response:
            raise HTTPException(status_code=404, detail="Cart not found")
        
        return cart_response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/items")
async def add_item_to_cart(
    item: CartItemCreate,
    user_id: Optional[UUID] = None,
    session: object = Depends(get_current_session),
    cart_service: CartService = Depends(get_cart_service)
):
    """Add item to cart"""
    try:
        # Get or create cart
        if user_id:
            cart = cart_service.get_or_create_cart(user_id=user_id)
        else:
            cart = cart_service.get_or_create_cart(session_id=session.session_id)
        
        # Add item to cart
        cart_item = cart_service.add_item(
            cart_id=cart.id,
            product_id=item.product_id,
            variant_id=item.variant_id,
            quantity=item.quantity
        )
        
        return {"message": "Item added to cart", "item_id": cart_item.id}
    
    except ProductNotFoundError:
        raise HTTPException(status_code=404, detail="Product not found")
    except InsufficientStockError:
        raise HTTPException(status_code=400, detail="Insufficient stock available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/items/{item_id}")
async def update_cart_item(
    item_id: UUID,
    item_update: CartItemUpdate,
    user_id: Optional[UUID] = None,
    session: object = Depends(get_current_session),
    cart_service: CartService = Depends(get_cart_service)
):
    """Update cart item quantity"""
    try:
        # Get cart
        if user_id:
            cart = cart_service.get_or_create_cart(user_id=user_id)
        else:
            cart = cart_service.get_or_create_cart(session_id=session.session_id)
        
        # Update item
        cart_item = cart_service.update_item_quantity(
            cart_id=cart.id,
            item_id=item_id,
            quantity=item_update.quantity
        )
        
        return {"message": "Item updated", "item_id": cart_item.id}
    
    except CartNotFoundError:
        raise HTTPException(status_code=404, detail="Cart item not found")
    except InsufficientStockError:
        raise HTTPException(status_code=400, detail="Insufficient stock available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/items/{item_id}")
async def remove_cart_item(
    item_id: UUID,
    user_id: Optional[UUID] = None,
    session: object = Depends(get_current_session),
    cart_service: CartService = Depends(get_cart_service)
):
    """Remove item from cart"""
    try:
        # Get cart
        if user_id:
            cart = cart_service.get_or_create_cart(user_id=user_id)
        else:
            cart = cart_service.get_or_create_cart(session_id=session.session_id)
        
        # Remove item
        success = cart_service.remove_item(cart_id=cart.id, item_id=item_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Cart item not found")
        
        return {"message": "Item removed from cart"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/")
async def clear_cart(
    user_id: Optional[UUID] = None,
    session: object = Depends(get_current_session),
    cart_service: CartService = Depends(get_cart_service)
):
    """Clear all items from cart"""
    try:
        # Get cart
        if user_id:
            cart = cart_service.get_or_create_cart(user_id=user_id)
        else:
            cart = cart_service.get_or_create_cart(session_id=session.session_id)
        
        # Clear cart
        success = cart_service.clear_cart(cart.id)
        
        return {"message": "Cart cleared", "items_removed": success}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/merge")
async def merge_guest_cart(
    user_id: UUID,
    session: object = Depends(get_current_session),
    cart_service: CartService = Depends(get_cart_service)
):
    """Merge guest cart with user cart on login"""
    try:
        merged_cart_id = cart_service.merge_carts(
            guest_session_id=session.session_id,
            user_id=user_id
        )
        
        if merged_cart_id:
            return {"message": "Carts merged successfully", "cart_id": merged_cart_id}
        else:
            return {"message": "No guest cart to merge"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Session Management Routes

@session_router.post("/", response_model=SessionResponse)
async def create_session(
    request: Request,
    response: Response,
    user_id: Optional[UUID] = None,
    session_service: SessionService = Depends(get_session_service)
):
    """Create new session"""
    try:
        ip_address = request.client.host
        user_agent = request.headers.get("user-agent")
        
        session = session_service.create_session(
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Set session cookie
        response.set_cookie(
            key="session_id",
            value=session.session_id,
            max_age=7 * 24 * 60 * 60,  # 7 days
            httponly=True,
            secure=True,
            samesite="lax"
        )
        
        return SessionResponse(
            session_id=session.session_id,
            user_id=session.user_id,
            cart_id=session.cart_id,
            created_at=session.created_at,
            last_activity=session.last_activity,
            expires_at=session.expires_at,
            is_active=session.is_active
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@session_router.get("/current", response_model=SessionResponse)
async def get_current_session_info(
    session: object = Depends(get_current_session)
):
    """Get current session information"""
    return SessionResponse(
        session_id=session.session_id,
        user_id=session.user_id,
        cart_id=session.cart_id,
        created_at=session.created_at,
        last_activity=session.last_activity,
        expires_at=session.expires_at,
        is_active=session.is_active
    )

@session_router.delete("/current")
async def invalidate_current_session(
    response: Response,
    session: object = Depends(get_current_session),
    session_service: SessionService = Depends(get_session_service)
):
    """Invalidate current session"""
    try:
        success = session_service.invalidate_session(session.session_id)
        
        # Clear session cookie
        response.delete_cookie(key="session_id")
        
        return {"message": "Session invalidated", "success": success}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))