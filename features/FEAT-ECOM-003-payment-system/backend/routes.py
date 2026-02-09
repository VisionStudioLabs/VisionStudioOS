"""
Payment System API Routes
Phase 5.0.3: Payment Processing (Stripe Integration)
"""

import os
import stripe
from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .models import (
    PaymentMethodCreate, PaymentMethodResponse,
    PaymentIntentCreate, PaymentIntentResponse,
    PaymentConfirm, RefundCreate, RefundResponse,
    TransactionResponse
)
from .services import PaymentService
from .exceptions import PaymentError, StripeError, PaymentMethodNotFoundError
from .database import get_db

# Configure Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_51234567890")

router = APIRouter(prefix="/api/payment", tags=["payment"])

def get_payment_service(db: Session = Depends(get_db)) -> PaymentService:
    return PaymentService(db)

def get_current_user_id() -> UUID:
    """Mock function to get current user ID - replace with actual auth"""
    return UUID("550e8400-e29b-41d4-a716-446655440000")

# Payment Methods

@router.post("/methods", response_model=PaymentMethodResponse)
async def add_payment_method(
    payment_method: PaymentMethodCreate,
    user_id: UUID = Depends(get_current_user_id),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Add payment method for user"""
    try:
        pm = payment_service.add_payment_method(
            user_id=user_id,
            stripe_payment_method_id=payment_method.stripe_payment_method_id,
            is_default=payment_method.is_default
        )
        return PaymentMethodResponse.from_orm(pm)
    
    except StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/methods", response_model=List[PaymentMethodResponse])
async def get_payment_methods(
    user_id: UUID = Depends(get_current_user_id),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Get user's payment methods"""
    try:
        methods = payment_service.get_user_payment_methods(user_id)
        return [PaymentMethodResponse.from_orm(pm) for pm in methods]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/methods/{method_id}")
async def delete_payment_method(
    method_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Delete payment method"""
    try:
        success = payment_service.delete_payment_method(user_id, method_id)
        if not success:
            raise HTTPException(status_code=404, detail="Payment method not found")
        
        return {"message": "Payment method deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Payment Intents

@router.post("/intents", response_model=PaymentIntentResponse)
async def create_payment_intent(
    intent_data: PaymentIntentCreate,
    user_id: UUID = Depends(get_current_user_id),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Create payment intent for checkout"""
    try:
        intent = payment_service.create_payment_intent(
            user_id=user_id,
            amount=intent_data.amount,
            cart_id=intent_data.cart_id,
            payment_method_id=intent_data.payment_method_id,
            metadata=intent_data.metadata
        )
        return PaymentIntentResponse.from_orm(intent)
    
    except PaymentError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/intents/{intent_id}/confirm", response_model=PaymentIntentResponse)
async def confirm_payment_intent(
    intent_id: UUID,
    confirm_data: PaymentConfirm,
    user_id: UUID = Depends(get_current_user_id),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Confirm payment intent"""
    try:
        intent = payment_service.confirm_payment(
            payment_intent_id=intent_id,
            payment_method_id=confirm_data.payment_method_id
        )
        return PaymentIntentResponse.from_orm(intent)
    
    except PaymentError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Refunds

@router.post("/refunds", response_model=RefundResponse)
async def create_refund(
    refund_data: RefundCreate,
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Create refund for transaction"""
    try:
        refund = payment_service.create_refund(
            transaction_id=refund_data.transaction_id,
            amount=refund_data.amount,
            reason=refund_data.reason
        )
        return RefundResponse.from_orm(refund)
    
    except PaymentError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Stripe Webhooks

@router.post("/webhooks/stripe")
async def stripe_webhook(
    request: Request,
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Handle Stripe webhooks"""
    try:
        payload = await request.body()
        sig_header = request.headers.get("stripe-signature")
        endpoint_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        
        if endpoint_secret:
            # Verify webhook signature
            try:
                event = stripe.Webhook.construct_event(
                    payload, sig_header, endpoint_secret
                )
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid payload")
            except stripe.error.SignatureVerificationError:
                raise HTTPException(status_code=400, detail="Invalid signature")
        else:
            # For testing without webhook secret
            import json
            event = json.loads(payload)
        
        # Process webhook event
        success = payment_service.handle_webhook_event(event)
        
        if success:
            return {"status": "success"}
        else:
            raise HTTPException(status_code=400, detail="Failed to process webhook")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Utility endpoints

@router.get("/config")
async def get_stripe_config():
    """Get Stripe publishable key for frontend"""
    return {
        "publishable_key": os.getenv("STRIPE_PUBLISHABLE_KEY", "pk_test_...")
    }

@router.get("/test-cards")
async def get_test_cards():
    """Get test card numbers for development"""
    return {
        "cards": [
            {
                "number": "4242424242424242",
                "brand": "visa",
                "description": "Visa - Success"
            },
            {
                "number": "4000000000000002",
                "brand": "visa", 
                "description": "Visa - Declined"
            },
            {
                "number": "4000000000009995",
                "brand": "visa",
                "description": "Visa - Insufficient funds"
            },
            {
                "number": "5555555555554444",
                "brand": "mastercard",
                "description": "Mastercard - Success"
            }
        ]
    }