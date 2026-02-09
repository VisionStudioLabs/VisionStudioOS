"""
Payment Service with Stripe Integration
Phase 5.0.3: Payment Processing (Stripe Integration)
"""

import os
import stripe
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import and_

from .models import (
    PaymentMethod, PaymentIntent, PaymentTransaction, Refund, WebhookEvent,
    PaymentStatus, TransactionStatus, RefundStatus
)
from .exceptions import PaymentError, StripeError, InsufficientFundsError

# Configure Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_...")

class StripeService:
    """Stripe API integration service"""
    
    @staticmethod
    def create_payment_intent(amount: Decimal, currency: str = "USD", 
                            payment_method: Optional[str] = None,
                            metadata: Optional[Dict[str, Any]] = None) -> stripe.PaymentIntent:
        """Create Stripe PaymentIntent"""
        try:
            intent_data = {
                "amount": int(amount * 100),  # Convert to cents
                "currency": currency.lower(),
                "automatic_payment_methods": {"enabled": True},
            }
            
            if payment_method:
                intent_data["payment_method"] = payment_method
                intent_data["confirmation_method"] = "manual"
                intent_data["confirm"] = True
            
            if metadata:
                intent_data["metadata"] = metadata
            
            return stripe.PaymentIntent.create(**intent_data)
        
        except stripe.error.StripeError as e:
            raise StripeError(f"Stripe API error: {str(e)}")
    
    @staticmethod
    def confirm_payment_intent(payment_intent_id: str, 
                             payment_method: Optional[str] = None) -> stripe.PaymentIntent:
        """Confirm Stripe PaymentIntent"""
        try:
            confirm_data = {}
            if payment_method:
                confirm_data["payment_method"] = payment_method
            
            return stripe.PaymentIntent.confirm(payment_intent_id, **confirm_data)
        
        except stripe.error.StripeError as e:
            raise StripeError(f"Stripe confirmation error: {str(e)}")
    
    @staticmethod
    def create_refund(charge_id: str, amount: Optional[Decimal] = None,
                     reason: Optional[str] = None) -> stripe.Refund:
        """Create Stripe Refund"""
        try:
            refund_data = {"charge": charge_id}
            
            if amount:
                refund_data["amount"] = int(amount * 100)
            
            if reason:
                refund_data["reason"] = reason
            
            return stripe.Refund.create(**refund_data)
        
        except stripe.error.StripeError as e:
            raise StripeError(f"Stripe refund error: {str(e)}")
    
    @staticmethod
    def attach_payment_method(payment_method_id: str, customer_id: str) -> stripe.PaymentMethod:
        """Attach payment method to customer"""
        try:
            return stripe.PaymentMethod.attach(
                payment_method_id,
                customer=customer_id
            )
        except stripe.error.StripeError as e:
            raise StripeError(f"Stripe attach error: {str(e)}")

class PaymentService:
    def __init__(self, db: Session):
        self.db = db
        self.stripe = StripeService()
    
    def create_payment_intent(self, user_id: UUID, amount: Decimal, 
                            cart_id: Optional[UUID] = None,
                            payment_method_id: Optional[UUID] = None,
                            metadata: Optional[Dict[str, Any]] = None) -> PaymentIntent:
        """Create payment intent for checkout"""
        
        # Get payment method if specified
        stripe_payment_method = None
        if payment_method_id:
            payment_method = self.db.query(PaymentMethod).filter(
                and_(
                    PaymentMethod.id == payment_method_id,
                    PaymentMethod.user_id == user_id,
                    PaymentMethod.is_active == True
                )
            ).first()
            
            if payment_method:
                stripe_payment_method = payment_method.stripe_payment_method_id
        
        # Create Stripe PaymentIntent
        stripe_intent = self.stripe.create_payment_intent(
            amount=amount,
            payment_method=stripe_payment_method,
            metadata=metadata or {}
        )
        
        # Save to database
        payment_intent = PaymentIntent(
            stripe_payment_intent_id=stripe_intent.id,
            user_id=user_id,
            cart_id=cart_id,
            amount=amount,
            currency=stripe_intent.currency.upper(),
            status=stripe_intent.status,
            client_secret=stripe_intent.client_secret,
            payment_method_id=payment_method_id,
            metadata=metadata
        )
        
        self.db.add(payment_intent)
        self.db.commit()
        self.db.refresh(payment_intent)
        
        return payment_intent
    
    def confirm_payment(self, payment_intent_id: UUID, 
                       payment_method_id: Optional[UUID] = None) -> PaymentIntent:
        """Confirm payment intent"""
        
        # Get payment intent from database
        payment_intent = self.db.query(PaymentIntent).filter(
            PaymentIntent.id == payment_intent_id
        ).first()
        
        if not payment_intent:
            raise PaymentError("Payment intent not found")
        
        # Get payment method if specified
        stripe_payment_method = None
        if payment_method_id:
            payment_method = self.db.query(PaymentMethod).filter(
                and_(
                    PaymentMethod.id == payment_method_id,
                    PaymentMethod.user_id == payment_intent.user_id,
                    PaymentMethod.is_active == True
                )
            ).first()
            
            if payment_method:
                stripe_payment_method = payment_method.stripe_payment_method_id
        
        # Confirm with Stripe
        stripe_intent = self.stripe.confirm_payment_intent(
            payment_intent.stripe_payment_intent_id,
            stripe_payment_method
        )
        
        # Update database
        payment_intent.status = stripe_intent.status
        payment_intent.payment_method_id = payment_method_id
        
        # Create transaction record if succeeded
        if stripe_intent.status == PaymentStatus.SUCCEEDED:
            charge = stripe_intent.charges.data[0] if stripe_intent.charges.data else None
            
            transaction = PaymentTransaction(
                payment_intent_id=payment_intent.id,
                stripe_charge_id=charge.id if charge else None,
                amount=payment_intent.amount,
                currency=payment_intent.currency,
                status=TransactionStatus.SUCCEEDED,
                receipt_url=charge.receipt_url if charge else None
            )
            
            self.db.add(transaction)
        
        self.db.commit()
        self.db.refresh(payment_intent)
        
        return payment_intent
    
    def add_payment_method(self, user_id: UUID, stripe_payment_method_id: str,
                          is_default: bool = False) -> PaymentMethod:
        """Add payment method for user"""
        
        # Get payment method details from Stripe
        try:
            stripe_pm = stripe.PaymentMethod.retrieve(stripe_payment_method_id)
        except stripe.error.StripeError as e:
            raise StripeError(f"Invalid payment method: {str(e)}")
        
        # If setting as default, unset other defaults
        if is_default:
            self.db.query(PaymentMethod).filter(
                and_(
                    PaymentMethod.user_id == user_id,
                    PaymentMethod.is_default == True
                )
            ).update({"is_default": False})
        
        # Create payment method record
        payment_method = PaymentMethod(
            user_id=user_id,
            stripe_payment_method_id=stripe_payment_method_id,
            type=stripe_pm.type,
            is_default=is_default
        )
        
        # Add card details if it's a card
        if stripe_pm.type == "card" and stripe_pm.card:
            payment_method.card_brand = stripe_pm.card.brand
            payment_method.card_last4 = stripe_pm.card.last4
            payment_method.card_exp_month = stripe_pm.card.exp_month
            payment_method.card_exp_year = stripe_pm.card.exp_year
        
        self.db.add(payment_method)
        self.db.commit()
        self.db.refresh(payment_method)
        
        return payment_method
    
    def get_user_payment_methods(self, user_id: UUID) -> List[PaymentMethod]:
        """Get all payment methods for user"""
        return self.db.query(PaymentMethod).filter(
            and_(
                PaymentMethod.user_id == user_id,
                PaymentMethod.is_active == True
            )
        ).order_by(PaymentMethod.is_default.desc(), PaymentMethod.created_at.desc()).all()
    
    def delete_payment_method(self, user_id: UUID, payment_method_id: UUID) -> bool:
        """Delete payment method"""
        payment_method = self.db.query(PaymentMethod).filter(
            and_(
                PaymentMethod.id == payment_method_id,
                PaymentMethod.user_id == user_id
            )
        ).first()
        
        if not payment_method:
            return False
        
        # Detach from Stripe
        try:
            stripe.PaymentMethod.detach(payment_method.stripe_payment_method_id)
        except stripe.error.StripeError:
            pass  # Continue even if Stripe detach fails
        
        # Soft delete
        payment_method.is_active = False
        self.db.commit()
        
        return True
    
    def create_refund(self, transaction_id: UUID, amount: Optional[Decimal] = None,
                     reason: Optional[str] = None) -> Refund:
        """Create refund for transaction"""
        
        # Get transaction
        transaction = self.db.query(PaymentTransaction).filter(
            PaymentTransaction.id == transaction_id
        ).first()
        
        if not transaction:
            raise PaymentError("Transaction not found")
        
        if not transaction.stripe_charge_id:
            raise PaymentError("No charge ID available for refund")
        
        # Calculate refund amount
        refund_amount = amount or (transaction.amount - transaction.refunded_amount)
        
        if refund_amount <= 0:
            raise PaymentError("Invalid refund amount")
        
        if refund_amount > (transaction.amount - transaction.refunded_amount):
            raise PaymentError("Refund amount exceeds available amount")
        
        # Create Stripe refund
        stripe_refund = self.stripe.create_refund(
            transaction.stripe_charge_id,
            refund_amount,
            reason
        )
        
        # Create refund record
        refund = Refund(
            transaction_id=transaction_id,
            stripe_refund_id=stripe_refund.id,
            amount=refund_amount,
            currency=stripe_refund.currency.upper(),
            reason=reason,
            status=stripe_refund.status,
            receipt_number=stripe_refund.receipt_number
        )
        
        self.db.add(refund)
        
        # Update transaction refunded amount
        transaction.refunded_amount += refund_amount
        if transaction.refunded_amount >= transaction.amount:
            transaction.status = TransactionStatus.REFUNDED
        
        self.db.commit()
        self.db.refresh(refund)
        
        return refund
    
    def handle_webhook_event(self, event_data: Dict[str, Any]) -> bool:
        """Handle Stripe webhook event"""
        
        event_id = event_data.get("id")
        event_type = event_data.get("type")
        
        if not event_id or not event_type:
            return False
        
        # Check if already processed
        existing_event = self.db.query(WebhookEvent).filter(
            WebhookEvent.stripe_event_id == event_id
        ).first()
        
        if existing_event and existing_event.processed:
            return True
        
        # Create or update webhook event record
        if not existing_event:
            webhook_event = WebhookEvent(
                stripe_event_id=event_id,
                event_type=event_type,
                data=event_data
            )
            self.db.add(webhook_event)
        else:
            webhook_event = existing_event
            webhook_event.data = event_data
        
        # Process specific event types
        try:
            if event_type == "payment_intent.succeeded":
                self._handle_payment_succeeded(event_data)
            elif event_type == "payment_intent.payment_failed":
                self._handle_payment_failed(event_data)
            elif event_type == "charge.dispute.created":
                self._handle_dispute_created(event_data)
            
            webhook_event.processed = True
            webhook_event.processed_at = func.now()
            
        except Exception as e:
            # Log error but don't fail webhook
            print(f"Webhook processing error: {str(e)}")
        
        self.db.commit()
        return True
    
    def _handle_payment_succeeded(self, event_data: Dict[str, Any]):
        """Handle successful payment webhook"""
        payment_intent_data = event_data.get("data", {}).get("object", {})
        stripe_intent_id = payment_intent_data.get("id")
        
        if not stripe_intent_id:
            return
        
        # Update payment intent status
        payment_intent = self.db.query(PaymentIntent).filter(
            PaymentIntent.stripe_payment_intent_id == stripe_intent_id
        ).first()
        
        if payment_intent:
            payment_intent.status = PaymentStatus.SUCCEEDED
            
            # Create transaction if not exists
            existing_transaction = self.db.query(PaymentTransaction).filter(
                PaymentTransaction.payment_intent_id == payment_intent.id
            ).first()
            
            if not existing_transaction:
                charges = payment_intent_data.get("charges", {}).get("data", [])
                charge = charges[0] if charges else {}
                
                transaction = PaymentTransaction(
                    payment_intent_id=payment_intent.id,
                    stripe_charge_id=charge.get("id"),
                    amount=payment_intent.amount,
                    currency=payment_intent.currency,
                    status=TransactionStatus.SUCCEEDED,
                    receipt_url=charge.get("receipt_url")
                )
                
                self.db.add(transaction)
    
    def _handle_payment_failed(self, event_data: Dict[str, Any]):
        """Handle failed payment webhook"""
        payment_intent_data = event_data.get("data", {}).get("object", {})
        stripe_intent_id = payment_intent_data.get("id")
        
        if not stripe_intent_id:
            return
        
        # Update payment intent status
        payment_intent = self.db.query(PaymentIntent).filter(
            PaymentIntent.stripe_payment_intent_id == stripe_intent_id
        ).first()
        
        if payment_intent:
            payment_intent.status = "payment_failed"
            
            # Create failed transaction record
            last_payment_error = payment_intent_data.get("last_payment_error", {})
            
            transaction = PaymentTransaction(
                payment_intent_id=payment_intent.id,
                amount=payment_intent.amount,
                currency=payment_intent.currency,
                status=TransactionStatus.FAILED,
                failure_code=last_payment_error.get("code"),
                failure_message=last_payment_error.get("message")
            )
            
            self.db.add(transaction)
    
    def _handle_dispute_created(self, event_data: Dict[str, Any]):
        """Handle dispute created webhook"""
        # This would typically trigger notifications and dispute management
        # For now, just log the event
        dispute_data = event_data.get("data", {}).get("object", {})
        charge_id = dispute_data.get("charge")
        
        print(f"Dispute created for charge: {charge_id}")
        # TODO: Implement dispute handling logic