"""
Shopping Cart Models
Phase 5.0.2: Shopping Cart & Session Management
"""

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, validator
from sqlalchemy import Column, String, Integer, DateTime, Boolean, DECIMAL, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID, INET
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()

class Cart(Base):
    __tablename__ = "carts"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    session_id = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    expires_at = Column(DateTime(timezone=True), default=lambda: datetime.utcnow() + timedelta(days=30))
    
    # Relationships
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")
    user = relationship("User", back_populates="carts")
    
    __table_args__ = (
        CheckConstraint(
            "(user_id IS NOT NULL AND session_id IS NULL) OR (user_id IS NULL AND session_id IS NOT NULL)",
            name="cart_user_or_session"
        ),
    )

class CartItem(Base):
    __tablename__ = "cart_items"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    cart_id = Column(PGUUID(as_uuid=True), ForeignKey("carts.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(PGUUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    variant_id = Column(PGUUID(as_uuid=True), ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=True)
    quantity = Column(Integer, nullable=False)
    price_snapshot = Column(DECIMAL(10, 2), nullable=False)
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    cart = relationship("Cart", back_populates="items")
    product = relationship("Product")
    variant = relationship("ProductVariant")
    
    __table_args__ = (
        CheckConstraint("quantity > 0 AND quantity <= 99", name="valid_quantity"),
        CheckConstraint("price_snapshot >= 0", name="valid_price"),
        UniqueConstraint("cart_id", "product_id", "variant_id", name="unique_cart_item"),
    )

class UserSession(Base):
    __tablename__ = "user_sessions"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    session_id = Column(String(255), unique=True, nullable=False)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    cart_id = Column(PGUUID(as_uuid=True), ForeignKey("carts.id", ondelete="SET NULL"), nullable=True)
    ip_address = Column(INET)
    user_agent = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), default=lambda: datetime.utcnow() + timedelta(days=7))
    is_active = Column(Boolean, default=True)
    
    # Relationships
    user = relationship("User")
    cart = relationship("Cart")

# Pydantic Models for API

class CartItemCreate(BaseModel):
    product_id: UUID
    variant_id: Optional[UUID] = None
    quantity: int = Field(ge=1, le=99)

class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, le=99)

class CartItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    variant_id: Optional[UUID]
    quantity: int
    price_snapshot: Decimal
    added_at: datetime
    
    # Product details (joined)
    product_name: Optional[str] = None
    product_image: Optional[str] = None
    variant_name: Optional[str] = None
    
    class Config:
        orm_mode = True

class CartSummary(BaseModel):
    item_count: int
    total_amount: Decimal
    subtotal: Decimal
    estimated_tax: Decimal = Decimal('0.00')
    estimated_shipping: Decimal = Decimal('0.00')

class CartResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID]
    session_id: Optional[str]
    items: List[CartItemResponse]
    summary: CartSummary
    created_at: datetime
    updated_at: datetime
    expires_at: datetime
    
    class Config:
        orm_mode = True

class SessionCreate(BaseModel):
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class SessionResponse(BaseModel):
    session_id: str
    user_id: Optional[UUID]
    cart_id: Optional[UUID]
    created_at: datetime
    last_activity: datetime
    expires_at: datetime
    is_active: bool
    
    class Config:
        orm_mode = True