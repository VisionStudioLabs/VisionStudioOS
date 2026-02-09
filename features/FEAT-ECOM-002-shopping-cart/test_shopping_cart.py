"""
Shopping Cart Test Cases
Phase 5.0.2: Shopping Cart & Session Management
"""

import pytest
from decimal import Decimal
from uuid import uuid4
from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from backend.main import app
from backend.models import Base, Cart, CartItem, UserSession
from backend.services import CartService, SessionService
from backend.database import get_db

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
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

class TestCartService:
    def setup_method(self):
        self.db = TestingSessionLocal()
        self.cart_service = CartService(self.db)
        self.session_service = SessionService(self.db)
        
        # Clean up database
        self.db.query(CartItem).delete()
        self.db.query(Cart).delete()
        self.db.query(UserSession).delete()
        self.db.commit()
    
    def teardown_method(self):
        self.db.close()
    
    def test_create_cart_for_user(self):
        """Test creating cart for authenticated user"""
        user_id = uuid4()
        cart = self.cart_service.get_or_create_cart(user_id=user_id)
        
        assert cart.user_id == user_id
        assert cart.session_id is None
        assert cart.expires_at > datetime.utcnow()
    
    def test_create_cart_for_session(self):
        """Test creating cart for guest session"""
        session_id = "test_session_123"
        cart = self.cart_service.get_or_create_cart(session_id=session_id)
        
        assert cart.session_id == session_id
        assert cart.user_id is None
        assert cart.expires_at > datetime.utcnow()
    
    def test_add_item_to_cart(self):
        """Test adding item to cart"""
        user_id = uuid4()
        product_id = uuid4()
        cart = self.cart_service.get_or_create_cart(user_id=user_id)
        
        # Mock product data
        self.cart_service._get_product_with_price = lambda pid, vid: {
            'id': pid, 'price': Decimal('29.99'), 'in_stock': True
        }
        
        cart_item = self.cart_service.add_item(
            cart_id=cart.id,
            product_id=product_id,
            quantity=2
        )
        
        assert cart_item.cart_id == cart.id
        assert cart_item.product_id == product_id
        assert cart_item.quantity == 2
        assert cart_item.price_snapshot == Decimal('29.99')
    
    def test_update_item_quantity(self):
        """Test updating cart item quantity"""
        user_id = uuid4()
        product_id = uuid4()
        cart = self.cart_service.get_or_create_cart(user_id=user_id)
        
        # Mock product data
        self.cart_service._get_product_with_price = lambda pid, vid: {
            'id': pid, 'price': Decimal('29.99'), 'in_stock': True
        }
        
        # Add item
        cart_item = self.cart_service.add_item(
            cart_id=cart.id,
            product_id=product_id,
            quantity=1
        )
        
        # Update quantity
        updated_item = self.cart_service.update_item_quantity(
            cart_id=cart.id,
            item_id=cart_item.id,
            quantity=3
        )
        
        assert updated_item.quantity == 3
    
    def test_remove_item_from_cart(self):
        """Test removing item from cart"""
        user_id = uuid4()
        product_id = uuid4()
        cart = self.cart_service.get_or_create_cart(user_id=user_id)
        
        # Mock product data
        self.cart_service._get_product_with_price = lambda pid, vid: {
            'id': pid, 'price': Decimal('29.99'), 'in_stock': True
        }
        
        # Add item
        cart_item = self.cart_service.add_item(
            cart_id=cart.id,
            product_id=product_id,
            quantity=1
        )
        
        # Remove item
        success = self.cart_service.remove_item(cart_id=cart.id, item_id=cart_item.id)
        assert success is True
        
        # Verify item is removed
        remaining_items = self.db.query(CartItem).filter(CartItem.cart_id == cart.id).all()
        assert len(remaining_items) == 0
    
    def test_clear_cart(self):
        """Test clearing all items from cart"""
        user_id = uuid4()
        cart = self.cart_service.get_or_create_cart(user_id=user_id)
        
        # Mock product data
        self.cart_service._get_product_with_price = lambda pid, vid: {
            'id': pid, 'price': Decimal('29.99'), 'in_stock': True
        }
        
        # Add multiple items
        for i in range(3):
            self.cart_service.add_item(
                cart_id=cart.id,
                product_id=uuid4(),
                quantity=1
            )
        
        # Clear cart
        success = self.cart_service.clear_cart(cart.id)
        assert success is True
        
        # Verify all items are removed
        remaining_items = self.db.query(CartItem).filter(CartItem.cart_id == cart.id).all()
        assert len(remaining_items) == 0
    
    def test_merge_carts(self):
        """Test merging guest cart with user cart"""
        user_id = uuid4()
        session_id = "guest_session_123"
        
        # Create guest cart with items
        guest_cart = self.cart_service.get_or_create_cart(session_id=session_id)
        
        # Mock product data
        self.cart_service._get_product_with_price = lambda pid, vid: {
            'id': pid, 'price': Decimal('29.99'), 'in_stock': True
        }
        
        product_id = uuid4()
        self.cart_service.add_item(
            cart_id=guest_cart.id,
            product_id=product_id,
            quantity=2
        )
        
        # Merge with user cart
        user_cart_id = self.cart_service.merge_carts(session_id, user_id)
        
        assert user_cart_id is not None
        
        # Verify guest cart is deleted
        deleted_cart = self.db.query(Cart).filter(Cart.session_id == session_id).first()
        assert deleted_cart is None
        
        # Verify user cart has the items
        user_cart = self.db.query(Cart).filter(Cart.id == user_cart_id).first()
        assert user_cart.user_id == user_id
        assert len(user_cart.items) == 1
        assert user_cart.items[0].product_id == product_id
        assert user_cart.items[0].quantity == 2

class TestSessionService:
    def setup_method(self):
        self.db = TestingSessionLocal()
        self.session_service = SessionService(self.db)
        
        # Clean up database
        self.db.query(UserSession).delete()
        self.db.commit()
    
    def teardown_method(self):
        self.db.close()
    
    def test_create_session(self):
        """Test creating new session"""
        user_id = uuid4()
        session = self.session_service.create_session(
            user_id=user_id,
            ip_address="192.168.1.1",
            user_agent="Test Browser"
        )
        
        assert session.user_id == user_id
        assert session.ip_address == "192.168.1.1"
        assert session.user_agent == "Test Browser"
        assert session.is_active is True
        assert session.expires_at > datetime.utcnow()
    
    def test_get_valid_session(self):
        """Test getting valid session"""
        session = self.session_service.create_session()
        
        retrieved_session = self.session_service.get_session(session.session_id)
        
        assert retrieved_session is not None
        assert retrieved_session.id == session.id
        assert retrieved_session.is_active is True
    
    def test_get_expired_session(self):
        """Test getting expired session returns None"""
        session = self.session_service.create_session()
        
        # Manually expire the session
        session.expires_at = datetime.utcnow() - timedelta(hours=1)
        self.db.commit()
        
        retrieved_session = self.session_service.get_session(session.session_id)
        assert retrieved_session is None
    
    def test_update_session_activity(self):
        """Test updating session activity"""
        session = self.session_service.create_session()
        original_activity = session.last_activity
        
        # Wait a moment and update activity
        import time
        time.sleep(0.1)
        
        success = self.session_service.update_session_activity(session.session_id)
        assert success is True
        
        # Refresh session from database
        self.db.refresh(session)
        assert session.last_activity > original_activity
    
    def test_invalidate_session(self):
        """Test invalidating session"""
        session = self.session_service.create_session()
        
        success = self.session_service.invalidate_session(session.session_id)
        assert success is True
        
        # Verify session is inactive
        self.db.refresh(session)
        assert session.is_active is False
        
        # Verify get_session returns None for inactive session
        retrieved_session = self.session_service.get_session(session.session_id)
        assert retrieved_session is None

class TestCartAPI:
    def test_get_empty_cart(self):
        """Test getting empty cart"""
        response = client.get("/api/cart/")
        assert response.status_code == 200
        
        cart_data = response.json()
        assert cart_data["items"] == []
        assert cart_data["summary"]["item_count"] == 0
    
    def test_add_item_to_cart_api(self):
        """Test adding item via API"""
        product_id = str(uuid4())
        
        response = client.post("/api/cart/items", json={
            "product_id": product_id,
            "quantity": 2
        })
        
        assert response.status_code == 200
        assert "item_id" in response.json()
    
    def test_get_cart_with_items(self):
        """Test getting cart with items"""
        product_id = str(uuid4())
        
        # Add item
        client.post("/api/cart/items", json={
            "product_id": product_id,
            "quantity": 1
        })
        
        # Get cart
        response = client.get("/api/cart/")
        assert response.status_code == 200
        
        cart_data = response.json()
        assert len(cart_data["items"]) == 1
        assert cart_data["summary"]["item_count"] == 1
        assert cart_data["items"][0]["product_id"] == product_id
    
    def test_update_cart_item_api(self):
        """Test updating cart item via API"""
        product_id = str(uuid4())
        
        # Add item
        add_response = client.post("/api/cart/items", json={
            "product_id": product_id,
            "quantity": 1
        })
        
        # Get cart to find item ID
        cart_response = client.get("/api/cart/")
        item_id = cart_response.json()["items"][0]["id"]
        
        # Update quantity
        update_response = client.put(f"/api/cart/items/{item_id}", json={
            "quantity": 3
        })
        
        assert update_response.status_code == 200
        
        # Verify update
        cart_response = client.get("/api/cart/")
        assert cart_response.json()["items"][0]["quantity"] == 3
    
    def test_remove_cart_item_api(self):
        """Test removing cart item via API"""
        product_id = str(uuid4())
        
        # Add item
        client.post("/api/cart/items", json={
            "product_id": product_id,
            "quantity": 1
        })
        
        # Get cart to find item ID
        cart_response = client.get("/api/cart/")
        item_id = cart_response.json()["items"][0]["id"]
        
        # Remove item
        remove_response = client.delete(f"/api/cart/items/{item_id}")
        assert remove_response.status_code == 200
        
        # Verify removal
        cart_response = client.get("/api/cart/")
        assert len(cart_response.json()["items"]) == 0
    
    def test_clear_cart_api(self):
        """Test clearing cart via API"""
        # Add multiple items
        for i in range(3):
            client.post("/api/cart/items", json={
                "product_id": str(uuid4()),
                "quantity": 1
            })
        
        # Clear cart
        clear_response = client.delete("/api/cart/")
        assert clear_response.status_code == 200
        
        # Verify cart is empty
        cart_response = client.get("/api/cart/")
        assert len(cart_response.json()["items"]) == 0

if __name__ == "__main__":
    pytest.main([__file__])