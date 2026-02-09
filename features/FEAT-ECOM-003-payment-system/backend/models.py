"""
Payment System Models
Phase 5.0.3: Payment Processing (Stripe Integration)
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, Dict, Any
from uuid import UUID, uuid4
from enum import Enum

from pydantic import BaseModel, Field, validator
from sqlalchemy import Column, String, Integer, DateTime, Boolean, DECIMAL, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()

class PaymentStatus(str, Enum):
    REQUIRES_PAYMENT_METHOD = "requires_payment_method"
    REQUIRES_CONFIRMATION = "requires_confirmation"
    REQUIRES_ACTION = "requires_action"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    CANCELED = "canceled"

class TransactionStatus(str, Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELED = "canceled"
    REFUNDED = "refunded"

class RefundStatus(str, Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELED = "canceled"

class PaymentMethod(Base):
    __tablename__ = "payment_methods"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    stripe_payment_method_id = Column(String(255), unique=True, nullable=False)
    type = Column(String(50), nullable=False)
    card_brand = Column(String(50))
    card_last4 = Column(String(4))
    card_exp_month = Column(Integer)
    card_exp_year = Column(Integer)
    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="payment_methods")
    payment_intents = relationship("PaymentIntent", back_populates="payment_method")

class PaymentIntent(Base):
    __tablename__ = "payment_intents"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    stripe_payment_intent_id = Column(String(255), unique=True, nullable=False)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    cart_id = Column(PGUUID(as_uuid=True), ForeignKey("carts.id", ondelete="SET NULL"))
    order_id = Column(PGUUID(as_uuid=True), ForeignKey("orders.id", ondelete="SET NULL"))
    amount = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    status = Column(String(50), nullable=False)
    client_secret = Column(String(255))
    payment_method_id = Column(PGUUID(as_uuid=True), ForeignKey("payment_methods.id", ondelete="SET NULL"))
    metadata = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User")
    cart = relationship("Cart")
    payment_method = relationship("PaymentMethod", back_populates="payment_intents")
    transactions = relationship("PaymentTransaction", back_populates="payment_intent")

class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    payment_intent_id = Column(PGUUID(as_uuid=True), ForeignKey("payment_intents.id", ondelete="CASCADE"), nullable=False)
    stripe_charge_id = Column(String(255))
    amount = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    status = Column(String(50), nullable=False)
    failure_code = Column(String(100))
    failure_message = Column(Text)
    receipt_url = Column(String(500))
    refunded_amount = Column(DECIMAL(10, 2), default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    payment_intent = relationship("PaymentIntent", back_populates="transactions")
    refunds = relationship("Refund", back_populates="transaction")

class Refund(Base):
    __tablename__ = "refunds"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    transaction_id = Column(PGUUID(as_uuid=True), ForeignKey("payment_transactions.id", ondelete="CASCADE"), nullable=False)
    stripe_refund_id = Column(String(255), unique=True, nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    reason = Column(String(100))
    status = Column(String(50), nullable=False)
    failure_reason = Column(String(255))
    receipt_number = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    transaction = relationship("PaymentTransaction", back_populates="refunds")

class WebhookEvent(Base):
    __tablename__ = "webhook_events"
    
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    stripe_event_id = Column(String(255), unique=True, nullable=False)
    event_type = Column(String(100), nullable=False)
    processed = Column(Boolean, default=False)
    data = Column(JSONB, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True))

# Pydantic Models for API

class PaymentMethodCreate(BaseModel):
    stripe_payment_method_id: str
    is_default: bool = False

class PaymentMethodResponse(BaseModel):
    id: UUID
    type: str
    card_brand: Optional[str]
    card_last4: Optional[str]
    card_exp_month: Optional[int]
    card_exp_year: Optional[int]
    is_default: bool
    is_active: bool
    created_at: datetime
    
    class Config:
        orm_mode = True

class PaymentIntentCreate(BaseModel):
    cart_id: Optional[UUID] = None
    amount: Decimal = Field(gt=0)
    currency: str = "USD"
    payment_method_id: Optional[UUID] = None
    metadata: Optional[Dict[str, Any]] = None

class PaymentIntentResponse(BaseModel):
    id: UUID
    stripe_payment_intent_id: str
    amount: Decimal
    currency: str
    status: str
    client_secret: Optional[str]
    created_at: datetime
    
    class Config:
        orm_mode = True

class PaymentConfirm(BaseModel):
    payment_intent_id: UUID
    payment_method_id: Optional[UUID] = None

class RefundCreate(BaseModel):
    transaction_id: UUID
    amount: Optional[Decimal] = None
    reason: Optional[str] = None

class RefundResponse(BaseModel):
    id: UUID
    stripe_refund_id: str
    amount: Decimal
    currency: str
    reason: Optional[str]
    status: str
    created_at: datetime
    
    class Config:
        orm_mode = True

class TransactionResponse(BaseModel):
    id: UUID
    stripe_charge_id: Optional[str]
    amount: Decimal
    currency: str
    status: str
    failure_code: Optional[str]
    failure_message: Optional[str]
    receipt_url: Optional[str]
    refunded_amount: Decimal
    created_at: datetime
    
    class Config:
        orm_mode = True