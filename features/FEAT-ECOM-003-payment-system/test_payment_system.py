"""
Payment System Test Cases
Phase 5.0.3: Payment Processing (Stripe Integration)
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from unittest.mock import Mock, patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from backend.main import app
from backend.models import Base, PaymentMethod, PaymentIntent, PaymentTransaction
from backend.services import PaymentService, StripeService
from backend.database import get_db

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_payment.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

class TestStripeService:
    @patch('stripe.PaymentIntent.create')
    def test_create_payment_intent(self, mock_create):
        """Test creating Stripe PaymentIntent"""
        mock_intent = Mock()
        mock_intent.id = "pi_test123"
        mock_intent.client_secret = "pi_test123_secret"
        mock_intent.status = "requires_payment_method"
        mock_intent.currency = "usd"
        mock_create.return_value = mock_intent
        
        result = StripeService.create_payment_intent(Decimal('99.99'))
        
        assert result.id == "pi_test123"
        assert result.client_secret == "pi_test123_secret"
        mock_create.assert_called_once()
    
    @patch('stripe.PaymentIntent.confirm')
    def test_confirm_payment_intent(self, mock_confirm):
        """Test confirming Stripe PaymentIntent"""
        mock_intent = Mock()
        mock_intent.id = "pi_test123"
        mock_intent.status = "succeeded"
        mock_confirm.return_value = mock_intent
        
        result = StripeService.confirm_payment_intent("pi_test123")
        
        assert result.status == "succeeded"
        mock_confirm.assert_called_once_with("pi_test123")

class TestPaymentService:
    def setup_method(self):
        self.db = TestingSessionLocal()
        self.payment_service = PaymentService(self.db)
        
        # Clean up database
        self.db.query(PaymentTransaction).delete()
        self.db.query(PaymentIntent).delete()
        self.db.query(PaymentMethod).delete()
        self.db.commit()
    
    def teardown_method(self):
        self.db.close()
    
    @patch.object(StripeService, 'create_payment_intent')
    def test_create_payment_intent(self, mock_stripe_create):
        """Test creating payment intent"""
        user_id = uuid4()
        amount = Decimal('99.99')
        
        # Mock Stripe response
        mock_intent = Mock()
        mock_intent.id = "pi_test123"
        mock_intent.client_secret = "pi_test123_secret"
        mock_intent.status = "requires_payment_method"
        mock_intent.currency = "usd"
        mock_stripe_create.return_value = mock_intent
        
        # Create payment intent
        intent = self.payment_service.create_payment_intent(
            user_id=user_id,
            amount=amount
        )
        
        assert intent.user_id == user_id
        assert intent.amount == amount
        assert intent.stripe_payment_intent_id == "pi_test123"
        assert intent.status == "requires_payment_method"
        assert intent.client_secret == "pi_test123_secret"
    
    def test_add_payment_method(self):
        """Test adding payment method"""
        user_id = uuid4()
        stripe_pm_id = "pm_test123"
        
        # Mock Stripe PaymentMethod
        with patch('stripe.PaymentMethod.retrieve') as mock_retrieve:
            mock_pm = Mock()
            mock_pm.id = stripe_pm_id
            mock_pm.type = "card"
            mock_pm.card = Mock()
            mock_pm.card.brand = "visa"
            mock_pm.card.last4 = "4242"
            mock_pm.card.exp_month = 12
            mock_pm.card.exp_year = 2025
            mock_retrieve.return_value = mock_pm
            
            # Add payment method
            pm = self.payment_service.add_payment_method(
                user_id=user_id,
                stripe_payment_method_id=stripe_pm_id,
                is_default=True
            )
            
            assert pm.user_id == user_id
            assert pm.stripe_payment_method_id == stripe_pm_id
            assert pm.type == "card"
            assert pm.card_brand == "visa"
            assert pm.card_last4 == "4242"
            assert pm.is_default is True
    
    def test_get_user_payment_methods(self):
        """Test getting user payment methods"""
        user_id = uuid4()
        
        # Create test payment methods
        pm1 = PaymentMethod(
            user_id=user_id,
            stripe_payment_method_id="pm_test1",
            type="card",
            card_brand="visa",
            card_last4="4242",
            is_default=True
        )
        pm2 = PaymentMethod(
            user_id=user_id,
            stripe_payment_method_id="pm_test2",
            type="card",
            card_brand="mastercard",
            card_last4="5555",
            is_default=False
        )
        
        self.db.add_all([pm1, pm2])
        self.db.commit()
        
        # Get payment methods
        methods = self.payment_service.get_user_payment_methods(user_id)
        
        assert len(methods) == 2
        assert methods[0].is_default is True  # Default should be first
        assert methods[1].is_default is False
    
    @patch.object(StripeService, 'confirm_payment_intent')
    def test_confirm_payment(self, mock_stripe_confirm):
        """Test confirming payment"""
        user_id = uuid4()
        
        # Create payment intent
        intent = PaymentIntent(
            stripe_payment_intent_id="pi_test123",
            user_id=user_id,
            amount=Decimal('99.99'),
            currency="USD",
            status="requires_confirmation"
        )
        self.db.add(intent)
        self.db.commit()
        
        # Mock Stripe confirmation
        mock_intent = Mock()
        mock_intent.status = "succeeded"
        mock_intent.charges = Mock()
        mock_intent.charges.data = [Mock()]
        mock_intent.charges.data[0].id = "ch_test123"
        mock_intent.charges.data[0].receipt_url = "https://receipt.url"
        mock_stripe_confirm.return_value = mock_intent
        
        # Confirm payment
        confirmed_intent = self.payment_service.confirm_payment(intent.id)
        
        assert confirmed_intent.status == "succeeded"
        
        # Check transaction was created
        transaction = self.db.query(PaymentTransaction).filter(
            PaymentTransaction.payment_intent_id == intent.id
        ).first()
        
        assert transaction is not None
        assert transaction.stripe_charge_id == "ch_test123"
        assert transaction.status == "succeeded"

class TestPaymentAPI:
    def test_get_stripe_config(self):
        """Test getting Stripe configuration"""
        response = client.get("/api/payment/config")
        assert response.status_code == 200
        
        data = response.json()
        assert "publishable_key" in data
    
    def test_get_test_cards(self):
        """Test getting test card numbers"""
        response = client.get("/api/payment/test-cards")
        assert response.status_code == 200
        
        data = response.json()
        assert "cards" in data
        assert len(data["cards"]) > 0
        
        # Check first card
        first_card = data["cards"][0]
        assert "number" in first_card
        assert "brand" in first_card
        assert "description" in first_card
    
    @patch.object(PaymentService, 'add_payment_method')
    def test_add_payment_method_api(self, mock_add_method):
        """Test adding payment method via API"""
        mock_pm = Mock()
        mock_pm.id = uuid4()
        mock_pm.stripe_payment_method_id = "pm_test123"
        mock_pm.type = "card"
        mock_pm.card_brand = "visa"
        mock_pm.card_last4 = "4242"
        mock_pm.is_default = True
        mock_pm.is_active = True
        mock_pm.created_at = "2024-01-01T00:00:00Z"
        mock_add_method.return_value = mock_pm
        
        response = client.post("/api/payment/methods", json={
            "stripe_payment_method_id": "pm_test123",
            "is_default": True
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["stripe_payment_method_id"] == "pm_test123"
    
    @patch.object(PaymentService, 'create_payment_intent')
    def test_create_payment_intent_api(self, mock_create_intent):
        """Test creating payment intent via API"""
        mock_intent = Mock()
        mock_intent.id = uuid4()
        mock_intent.stripe_payment_intent_id = "pi_test123"
        mock_intent.amount = Decimal('99.99')
        mock_intent.currency = "USD"
        mock_intent.status = "requires_payment_method"
        mock_intent.client_secret = "pi_test123_secret"
        mock_intent.created_at = "2024-01-01T00:00:00Z"
        mock_create_intent.return_value = mock_intent
        
        response = client.post("/api/payment/intents", json={
            "amount": 99.99,
            "currency": "USD"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["stripe_payment_intent_id"] == "pi_test123"
        assert data["amount"] == 99.99
        assert data["status"] == "requires_payment_method"

if __name__ == "__main__":
    pytest.main([__file__])