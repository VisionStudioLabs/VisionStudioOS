import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './ShoppingCart.css';

const API_BASE_URL = 'http://localhost:8000/api';

const ShoppingCart = () => {
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/cart/`, {
        withCredentials: true
      });
      setCart(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load cart');
      console.error('Error fetching cart:', err);
    } finally {
      setLoading(false);
    }
  };

  const updateQuantity = async (itemId, newQuantity) => {
    if (newQuantity < 1) {
      await removeItem(itemId);
      return;
    }

    try {
      await axios.put(`${API_BASE_URL}/cart/items/${itemId}`, {
        quantity: newQuantity
      }, {
        withCredentials: true
      });
      await fetchCart();
    } catch (err) {
      setError('Failed to update item quantity');
      console.error('Error updating quantity:', err);
    }
  };

  const removeItem = async (itemId) => {
    try {
      await axios.delete(`${API_BASE_URL}/cart/items/${itemId}`, {
        withCredentials: true
      });
      await fetchCart();
    } catch (err) {
      setError('Failed to remove item');
      console.error('Error removing item:', err);
    }
  };

  const clearCart = async () => {
    try {
      await axios.delete(`${API_BASE_URL}/cart/`, {
        withCredentials: true
      });
      await fetchCart();
    } catch (err) {
      setError('Failed to clear cart');
      console.error('Error clearing cart:', err);
    }
  };

  const addToCart = async (productId, quantity = 1) => {
    try {
      await axios.post(`${API_BASE_URL}/cart/items`, {
        product_id: productId,
        quantity: quantity
      }, {
        withCredentials: true
      });
      await fetchCart();
    } catch (err) {
      setError('Failed to add item to cart');
      console.error('Error adding to cart:', err);
    }
  };

  if (loading) {
    return (
      <div className="cart-container">
        <div className="loading">Loading cart...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="cart-container">
        <div className="error">{error}</div>
        <button onClick={fetchCart} className="retry-btn">Retry</button>
      </div>
    );
  }

  return (
    <div className="cart-container">
      <div className="cart-header">
        <h2>Shopping Cart</h2>
        {cart?.items?.length > 0 && (
          <button onClick={clearCart} className="clear-cart-btn">
            Clear Cart
          </button>
        )}
      </div>

      {!cart?.items || cart.items.length === 0 ? (
        <div className="empty-cart">
          <p>Your cart is empty</p>
          <div className="demo-products">
            <h3>Demo Products</h3>
            <div className="product-grid">
              <div className="demo-product">
                <h4>Sample Product 1</h4>
                <p>$29.99</p>
                <button 
                  onClick={() => addToCart('550e8400-e29b-41d4-a716-446655440010')}
                  className="add-to-cart-btn"
                >
                  Add to Cart
                </button>
              </div>
              <div className="demo-product">
                <h4>Sample Product 2</h4>
                <p>$49.99</p>
                <button 
                  onClick={() => addToCart('550e8400-e29b-41d4-a716-446655440011')}
                  className="add-to-cart-btn"
                >
                  Add to Cart
                </button>
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="cart-content">
          <div className="cart-items">
            {cart.items.map((item) => (
              <div key={item.id} className="cart-item">
                <div className="item-info">
                  <h4>{item.product_name || `Product ${item.product_id.slice(0, 8)}`}</h4>
                  <p className="item-price">${item.price_snapshot}</p>
                </div>
                
                <div className="quantity-controls">
                  <button 
                    onClick={() => updateQuantity(item.id, item.quantity - 1)}
                    className="quantity-btn"
                  >
                    -
                  </button>
                  <span className="quantity">{item.quantity}</span>
                  <button 
                    onClick={() => updateQuantity(item.id, item.quantity + 1)}
                    className="quantity-btn"
                  >
                    +
                  </button>
                </div>
                
                <div className="item-total">
                  ${(item.price_snapshot * item.quantity).toFixed(2)}
                </div>
                
                <button 
                  onClick={() => removeItem(item.id)}
                  className="remove-btn"
                >
                  Remove
                </button>
              </div>
            ))}
          </div>

          <div className="cart-summary">
            <div className="summary-row">
              <span>Subtotal ({cart.summary.item_count} items):</span>
              <span>${cart.summary.subtotal}</span>
            </div>
            <div className="summary-row">
              <span>Estimated Tax:</span>
              <span>${cart.summary.estimated_tax}</span>
            </div>
            <div className="summary-row">
              <span>Estimated Shipping:</span>
              <span>${cart.summary.estimated_shipping}</span>
            </div>
            <div className="summary-row total">
              <span>Total:</span>
              <span>${cart.summary.total_amount}</span>
            </div>
            
            <button className="checkout-btn">
              Proceed to Checkout
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ShoppingCart;