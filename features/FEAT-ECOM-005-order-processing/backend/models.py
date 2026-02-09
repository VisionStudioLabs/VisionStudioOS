"""
Order Management Models
Phase 5.0.4: Order Management & Fulfillment
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID, uuid4
from enum import Enum

from pydantic import BaseModel, Field, validator
from sqlalchemy import Column, String, Integer, DateTime, DECIMAL, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class ShipmentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    EXCEPTION = "exception"
    RETURNED = "returned"

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    order_number = Column(String(50), unique=True, nullable=False)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    cart_id = Column(PGUUID(as_uuid=True), ForeignKey("carts.id", ondelete="SET NULL"))
    payment_intent_id = Column(PGUUID(as_uuid=True), ForeignKey("payment_intents.id", ondelete="SET NULL"))
    
    # Order details
    status = Column(String(50), nullable=False, default="pending")
    subtotal = Column(DECIMAL(10, 2), nullable=False)
    tax_amount = Column(DECIMAL(10, 2), nullable=False, default=0)
    shipping_amount = Column(DECIMAL(10, 2), nullable=False, default=0)
    discount_amount = Column(DECIMAL(10, 2), nullable=False, default=0)
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    
    # Shipping information
    shipping_address_line1 = Column(String(255))
    shipping_address_line2 = Column(String(255))
    shipping_city = Column(String(100))
    shipping_state = Column(String(100))
    shipping_postal_code = Column(String(20))
    shipping_country = Column(String(2), default="US")
    shipping_method = Column(String(50))
    
    # Billing information
    billing_address_line1 = Column(String(255))
    billing_address_line2 = Column(String(255))
    billing_city = Column(String(100))
    billing_state = Column(String(100))
    billing_postal_code = Column(String(20))
    billing_country = Column(String(2), default="US")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    shipped_at = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    
    # Customer info
    customer_email = Column(String(255))
    customer_phone = Column(String(20))
    
    # Notes
    notes = Column(Text)
    
    # Relationships
    user = relationship("User")
    cart = relationship("Cart")
    payment_intent = relationship("PaymentIntent")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    status_history = relationship("OrderStatusHistory", back_populates="order", cascade="all, delete-orphan")
    shipments = relationship("Shipment", back_populates="order", cascade="all, delete-orphan")

class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id = Column(PGUUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(PGUUID(as_uuid=True), ForeignKey("products.id", ondelete="RESTRICT"), nullable=False)
    variant_id = Column(PGUUID(as_uuid=True), ForeignKey("product_variants.id", ondelete="RESTRICT"))
    
    # Item details
    quantity = Column(Integer, nullable=False)
    unit_price = Column(DECIMAL(10, 2), nullable=False)
    total_price = Column(DECIMAL(10, 2), nullable=False)
    
    # Product snapshot
    product_name = Column(String(255), nullable=False)
    product_sku = Column(String(100))
    variant_name = Column(String(255))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product")
    variant = relationship("ProductVariant")

class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id = Column(PGUUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(50), nullable=False)
    previous_status = Column(String(50))
    notes = Column(Text)
    created_by = Column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    order = relationship("Order", back_populates="status_history")
    created_by_user = relationship("User")

class Shipment(Base):
    __tablename__ = "shipments"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id = Column(PGUUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    tracking_number = Column(String(255), unique=True)
    carrier = Column(String(100))
    service_type = Column(String(100))
    
    # Shipping details
    shipped_at = Column(DateTime(timezone=True))
    estimated_delivery = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    
    # Address
    shipping_address_line1 = Column(String(255), nullable=False)
    shipping_address_line2 = Column(String(255))
    shipping_city = Column(String(100), nullable=False)
    shipping_state = Column(String(100), nullable=False)
    shipping_postal_code = Column(String(20), nullable=False)
    shipping_country = Column(String(2), default="US")
    
    # Costs
    shipping_cost = Column(DECIMAL(10, 2), default=0)
    insurance_cost = Column(DECIMAL(10, 2), default=0)
    
    status = Column(String(50), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    order = relationship("Order", back_populates="shipments")
    items = relationship("ShipmentItem", back_populates="shipment", cascade="all, delete-orphan")

class ShipmentItem(Base):
    __tablename__ = "shipment_items"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    shipment_id = Column(PGUUID(as_uuid=True), ForeignKey("shipments.id", ondelete="CASCADE"), nullable=False)
    order_item_id = Column(PGUUID(as_uuid=True), ForeignKey("order_items.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    shipment = relationship("Shipment", back_populates="items")
    order_item = relationship("OrderItem")

# Pydantic Models for API

class AddressBase(BaseModel):
    line1: str
    line2: Optional[str] = None
    city: str
    state: str
    postal_code: str
    country: str = "US"

class OrderItemCreate(BaseModel):
    product_id: UUID
    variant_id: Optional[UUID] = None
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(gt=0)

class OrderCreate(BaseModel):
    cart_id: Optional[UUID] = None
    payment_intent_id: Optional[UUID] = None
    shipping_address: AddressBase
    billing_address: Optional[AddressBase] = None
    shipping_method: Optional[str] = None
    customer_email: str
    customer_phone: Optional[str] = None
    notes: Optional[str] = None

class OrderItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    variant_id: Optional[UUID]
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    product_name: str
    product_sku: Optional[str]
    variant_name: Optional[str]
    
    class Config:
        orm_mode = True

class OrderStatusHistoryResponse(BaseModel):
    id: UUID
    status: str
    previous_status: Optional[str]
    notes: Optional[str]
    created_at: datetime
    
    class Config:
        orm_mode = True

class OrderResponse(BaseModel):
    id: UUID
    order_number: str
    user_id: Optional[UUID]
    status: str
    subtotal: Decimal
    tax_amount: Decimal
    shipping_amount: Decimal
    discount_amount: Decimal
    total_amount: Decimal
    currency: str
    
    # Addresses
    shipping_address_line1: Optional[str]
    shipping_address_line2: Optional[str]
    shipping_city: Optional[str]
    shipping_state: Optional[str]
    shipping_postal_code: Optional[str]
    shipping_country: Optional[str]
    shipping_method: Optional[str]
    
    # Customer info
    customer_email: Optional[str]
    customer_phone: Optional[str]
    
    # Timestamps
    created_at: datetime
    updated_at: datetime
    shipped_at: Optional[datetime]
    delivered_at: Optional[datetime]
    
    # Related data
    items: List[OrderItemResponse] = []
    status_history: List[OrderStatusHistoryResponse] = []
    
    class Config:
        orm_mode = True

class OrderUpdate(BaseModel):
    status: Optional[str] = None
    shipping_method: Optional[str] = None
    notes: Optional[str] = None

class ShipmentCreate(BaseModel):
    order_id: UUID
    carrier: str
    service_type: str
    tracking_number: Optional[str] = None
    item_quantities: dict  # {order_item_id: quantity}

class ShipmentResponse(BaseModel):
    id: UUID
    order_id: UUID
    tracking_number: Optional[str]
    carrier: str
    service_type: str
    status: str
    shipped_at: Optional[datetime]
    estimated_delivery: Optional[datetime]
    delivered_at: Optional[datetime]
    shipping_cost: Decimal
    created_at: datetime
    
    class Config:
        orm_mode = True