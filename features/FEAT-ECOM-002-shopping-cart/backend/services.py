"""
Shopping Cart Service
Phase 5.0.2: Shopping Cart & Session Management
"""

import secrets
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List
from uuid import UUID

from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_

from .models import Cart, CartItem, UserSession, CartResponse, CartSummary, CartItemResponse
from .exceptions import CartNotFoundError, ProductNotFoundError, InsufficientStockError

class CartService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_or_create_cart(self, user_id: Optional[UUID] = None, session_id: Optional[str] = None) -> Cart:
        """Get existing cart or create new one"""
        if user_id:
            cart = self.db.query(Cart).filter(Cart.user_id == user_id).first()
        elif session_id:
            cart = self.db.query(Cart).filter(Cart.session_id == session_id).first()
        else:
            raise ValueError("Either user_id or session_id must be provided")
        
        if not cart:
            cart = Cart(
                user_id=user_id,
                session_id=session_id,
                expires_at=datetime.utcnow() + timedelta(days=30)
            )
            self.db.add(cart)
            self.db.commit()
            self.db.refresh(cart)
        
        return cart
    
    def add_item(self, cart_id: UUID, product_id: UUID, quantity: int, 
                 variant_id: Optional[UUID] = None) -> CartItem:
        """Add item to cart or update quantity if exists"""
        # Validate product exists and get current price
        product = self._get_product_with_price(product_id, variant_id)
        
        # Check stock availability
        if not self._check_stock_availability(product_id, variant_id, quantity):
            raise InsufficientStockError("Insufficient stock available")
        
        # Check if item already exists in cart
        existing_item = self.db.query(CartItem).filter(
            and_(
                CartItem.cart_id == cart_id,
                CartItem.product_id == product_id,
                CartItem.variant_id == variant_id
            )
        ).first()
        
        if existing_item:
            # Update quantity
            new_quantity = existing_item.quantity + quantity
            if new_quantity > 99:
                new_quantity = 99
            
            existing_item.quantity = new_quantity
            existing_item.price_snapshot = product['price']
            self.db.commit()
            return existing_item
        else:
            # Create new cart item
            cart_item = CartItem(
                cart_id=cart_id,
                product_id=product_id,
                variant_id=variant_id,
                quantity=quantity,
                price_snapshot=product['price']
            )
            self.db.add(cart_item)
            self.db.commit()
            self.db.refresh(cart_item)
            return cart_item
    
    def update_item_quantity(self, cart_id: UUID, item_id: UUID, quantity: int) -> CartItem:
        """Update cart item quantity"""
        cart_item = self.db.query(CartItem).filter(
            and_(CartItem.id == item_id, CartItem.cart_id == cart_id)
        ).first()
        
        if not cart_item:
            raise CartNotFoundError("Cart item not found")
        
        # Check stock availability
        if not self._check_stock_availability(cart_item.product_id, cart_item.variant_id, quantity):
            raise InsufficientStockError("Insufficient stock available")
        
        cart_item.quantity = quantity
        self.db.commit()
        return cart_item
    
    def remove_item(self, cart_id: UUID, item_id: UUID) -> bool:
        """Remove item from cart"""
        cart_item = self.db.query(CartItem).filter(
            and_(CartItem.id == item_id, CartItem.cart_id == cart_id)
        ).first()
        
        if not cart_item:
            return False
        
        self.db.delete(cart_item)
        self.db.commit()
        return True
    
    def clear_cart(self, cart_id: UUID) -> bool:
        """Clear all items from cart"""
        deleted_count = self.db.query(CartItem).filter(CartItem.cart_id == cart_id).delete()
        self.db.commit()
        return deleted_count > 0
    
    def get_cart_with_items(self, cart_id: UUID) -> Optional[CartResponse]:
        """Get cart with all items and calculated summary"""
        cart = self.db.query(Cart).options(
            joinedload(Cart.items).joinedload(CartItem.product),
            joinedload(Cart.items).joinedload(CartItem.variant)
        ).filter(Cart.id == cart_id).first()
        
        if not cart:
            return None
        
        # Build cart items response
        cart_items = []
        subtotal = Decimal('0.00')
        
        for item in cart.items:
            item_total = item.price_snapshot * item.quantity
            subtotal += item_total
            
            cart_items.append(CartItemResponse(
                id=item.id,
                product_id=item.product_id,
                variant_id=item.variant_id,
                quantity=item.quantity,
                price_snapshot=item.price_snapshot,
                added_at=item.added_at,
                product_name=item.product.name if item.product else None,
                product_image=item.product.image_url if item.product else None,
                variant_name=item.variant.name if item.variant else None
            ))
        
        # Calculate summary
        estimated_tax = subtotal * Decimal('0.08')  # 8% tax rate
        estimated_shipping = Decimal('9.99') if subtotal < Decimal('50.00') else Decimal('0.00')
        total_amount = subtotal + estimated_tax + estimated_shipping
        
        summary = CartSummary(
            item_count=len(cart_items),
            subtotal=subtotal,
            estimated_tax=estimated_tax,
            estimated_shipping=estimated_shipping,
            total_amount=total_amount
        )
        
        return CartResponse(
            id=cart.id,
            user_id=cart.user_id,
            session_id=cart.session_id,
            items=cart_items,
            summary=summary,
            created_at=cart.created_at,
            updated_at=cart.updated_at,
            expires_at=cart.expires_at
        )
    
    def merge_carts(self, guest_session_id: str, user_id: UUID) -> Optional[UUID]:
        """Merge guest cart with user cart"""
        # Find guest cart
        guest_cart = self.db.query(Cart).filter(Cart.session_id == guest_session_id).first()
        if not guest_cart:
            return None
        
        # Get or create user cart
        user_cart = self.get_or_create_cart(user_id=user_id)
        
        # Move items from guest cart to user cart
        for item in guest_cart.items:
            try:
                self.add_item(
                    cart_id=user_cart.id,
                    product_id=item.product_id,
                    variant_id=item.variant_id,
                    quantity=item.quantity
                )
            except Exception:
                # Skip items that can't be merged (e.g., out of stock)
                continue
        
        # Delete guest cart
        self.db.delete(guest_cart)
        self.db.commit()
        
        return user_cart.id
    
    def cleanup_expired_carts(self) -> int:
        """Remove expired carts"""
        deleted_count = self.db.query(Cart).filter(
            Cart.expires_at < datetime.utcnow()
        ).delete()
        self.db.commit()
        return deleted_count
    
    def _get_product_with_price(self, product_id: UUID, variant_id: Optional[UUID] = None) -> dict:
        """Get product and current price"""
        # This would typically query the product service
        # For now, return mock data
        return {
            'id': product_id,
            'name': 'Sample Product',
            'price': Decimal('29.99'),
            'in_stock': True,
            'stock_quantity': 100
        }
    
    def _check_stock_availability(self, product_id: UUID, variant_id: Optional[UUID], quantity: int) -> bool:
        """Check if requested quantity is available in stock"""
        # This would typically query the inventory service
        # For now, return True for demo
        return True

class SessionService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_session(self, user_id: Optional[UUID] = None, ip_address: Optional[str] = None, 
                      user_agent: Optional[str] = None) -> UserSession:
        """Create new user session"""
        session_id = secrets.token_urlsafe(32)
        
        session = UserSession(
            session_id=session_id,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=datetime.utcnow() + timedelta(days=7)
        )
        
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        return session
    
    def get_session(self, session_id: str) -> Optional[UserSession]:
        """Get session by ID"""
        return self.db.query(UserSession).filter(
            and_(
                UserSession.session_id == session_id,
                UserSession.is_active == True,
                UserSession.expires_at > datetime.utcnow()
            )
        ).first()
    
    def update_session_activity(self, session_id: str) -> bool:
        """Update session last activity"""
        session = self.get_session(session_id)
        if session:
            session.last_activity = datetime.utcnow()
            self.db.commit()
            return True
        return False
    
    def invalidate_session(self, session_id: str) -> bool:
        """Invalidate session"""
        session = self.get_session(session_id)
        if session:
            session.is_active = False
            self.db.commit()
            return True
        return False
    
    def cleanup_expired_sessions(self) -> int:
        """Remove expired sessions"""
        deleted_count = self.db.query(UserSession).filter(
            or_(
                UserSession.expires_at < datetime.utcnow(),
                UserSession.is_active == False
            )
        ).delete()
        self.db.commit()
        return deleted_count