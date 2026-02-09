import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './OrderManagement.css';

const API_BASE_URL = 'http://localhost:8002/api/orders';

const OrderManagement = () => {
  const [orders, setOrders] = useState([]);
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [statusFilter, setStatusFilter] = useState('');

  useEffect(() => {
    fetchOrders();
  }, [statusFilter]);

  const fetchOrders = async () => {
    try {
      setLoading(true);
      const params = statusFilter ? { status: statusFilter } : {};
      const response = await axios.get(API_BASE_URL, { params });
      setOrders(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to load orders');
      console.error('Error fetching orders:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchOrderDetails = async (orderId) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/${orderId}`);
      setSelectedOrder(response.data);
    } catch (err) {
      setError('Failed to load order details');
      console.error('Error fetching order details:', err);
    }
  };

  const updateOrderStatus = async (orderId, newStatus, notes = '') => {
    try {
      await axios.patch(`${API_BASE_URL}/${orderId}`, {
        status: newStatus,
        notes: notes
      });
      
      // Refresh orders and selected order
      await fetchOrders();
      if (selectedOrder && selectedOrder.id === orderId) {
        await fetchOrderDetails(orderId);
      }
    } catch (err) {
      setError('Failed to update order status');
      console.error('Error updating order status:', err);
    }
  };

  const cancelOrder = async (orderId, reason = '') => {
    try {
      await axios.post(`${API_BASE_URL}/${orderId}/cancel`, {
        reason: reason
      });
      
      await fetchOrders();
      if (selectedOrder && selectedOrder.id === orderId) {
        await fetchOrderDetails(orderId);
      }
    } catch (err) {
      setError('Failed to cancel order');
      console.error('Error cancelling order:', err);
    }
  };

  const createDemoOrder = async () => {
    try {
      const demoOrder = {
        cart_id: '550e8400-e29b-41d4-a716-446655440001',
        shipping_address: {
          line1: '123 Main St',
          city: 'New York',
          state: 'NY',
          postal_code: '10001',
          country: 'US'
        },
        customer_email: 'demo@example.com',
        customer_phone: '+1-555-0123',
        shipping_method: 'standard'
      };
      
      await axios.post(API_BASE_URL, demoOrder);
      await fetchOrders();
    } catch (err) {
      setError('Failed to create demo order');
      console.error('Error creating demo order:', err);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: '#ffc107',
      confirmed: '#17a2b8',
      processing: '#fd7e14',
      shipped: '#6f42c1',
      delivered: '#28a745',
      cancelled: '#dc3545',
      refunded: '#6c757d'
    };
    return colors[status] || '#6c757d';
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <div className="order-management">
        <div className="loading">Loading orders...</div>
      </div>
    );
  }

  return (
    <div className="order-management">
      <div className="order-header">
        <h2>Order Management</h2>
        <div className="header-actions">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="status-filter"
          >
            <option value="">All Orders</option>
            <option value="pending">Pending</option>
            <option value="confirmed">Confirmed</option>
            <option value="processing">Processing</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
          </select>
          <button onClick={createDemoOrder} className="demo-order-btn">
            Create Demo Order
          </button>
        </div>
      </div>

      {error && (
        <div className="error-message">
          {error}
          <button onClick={() => setError(null)} className="close-error">×</button>
        </div>
      )}

      <div className="order-content">
        <div className="orders-list">
          {orders.length === 0 ? (
            <div className="empty-orders">
              <p>No orders found</p>
              <button onClick={createDemoOrder} className="create-demo-btn">
                Create Demo Order
              </button>
            </div>
          ) : (
            orders.map((order) => (
              <div
                key={order.id}
                className={`order-card ${selectedOrder?.id === order.id ? 'selected' : ''}`}
                onClick={() => fetchOrderDetails(order.id)}
              >
                <div className="order-card-header">
                  <span className="order-number">#{order.order_number}</span>
                  <span
                    className="order-status"
                    style={{ backgroundColor: getStatusColor(order.status) }}
                  >
                    {order.status.toUpperCase()}
                  </span>
                </div>
                <div className="order-card-body">
                  <div className="order-info">
                    <span className="order-total">{formatCurrency(order.total_amount)}</span>
                    <span className="order-date">{formatDate(order.created_at)}</span>
                  </div>
                  <div className="order-customer">
                    {order.customer_email}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {selectedOrder && (
          <div className="order-details">
            <div className="order-details-header">
              <h3>Order #{selectedOrder.order_number}</h3>
              <button
                onClick={() => setSelectedOrder(null)}
                className="close-details"
              >
                ×
              </button>
            </div>

            <div className="order-details-content">
              <div className="order-summary">
                <div className="summary-row">
                  <span>Status:</span>
                  <span
                    className="status-badge"
                    style={{ backgroundColor: getStatusColor(selectedOrder.status) }}
                  >
                    {selectedOrder.status.toUpperCase()}
                  </span>
                </div>
                <div className="summary-row">
                  <span>Total:</span>
                  <span className="total-amount">
                    {formatCurrency(selectedOrder.total_amount)}
                  </span>
                </div>
                <div className="summary-row">
                  <span>Created:</span>
                  <span>{formatDate(selectedOrder.created_at)}</span>
                </div>
                {selectedOrder.shipped_at && (
                  <div className="summary-row">
                    <span>Shipped:</span>
                    <span>{formatDate(selectedOrder.shipped_at)}</span>
                  </div>
                )}
                {selectedOrder.delivered_at && (
                  <div className="summary-row">
                    <span>Delivered:</span>
                    <span>{formatDate(selectedOrder.delivered_at)}</span>
                  </div>
                )}
              </div>

              <div className="order-items">
                <h4>Items</h4>
                {selectedOrder.items.map((item) => (
                  <div key={item.id} className="order-item">
                    <div className="item-info">
                      <span className="item-name">{item.product_name}</span>
                      {item.variant_name && (
                        <span className="item-variant">({item.variant_name})</span>
                      )}
                    </div>
                    <div className="item-details">
                      <span className="item-quantity">Qty: {item.quantity}</span>
                      <span className="item-price">{formatCurrency(item.total_price)}</span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="shipping-info">
                <h4>Shipping Address</h4>
                <div className="address">
                  {selectedOrder.shipping_address_line1}<br />
                  {selectedOrder.shipping_address_line2 && (
                    <>{selectedOrder.shipping_address_line2}<br /></>
                  )}
                  {selectedOrder.shipping_city}, {selectedOrder.shipping_state} {selectedOrder.shipping_postal_code}<br />
                  {selectedOrder.shipping_country}
                </div>
              </div>

              <div className="order-actions">
                <h4>Actions</h4>
                <div className="action-buttons">
                  {selectedOrder.status === 'pending' && (
                    <button
                      onClick={() => updateOrderStatus(selectedOrder.id, 'confirmed')}
                      className="action-btn confirm-btn"
                    >
                      Confirm Order
                    </button>
                  )}
                  
                  {selectedOrder.status === 'confirmed' && (
                    <button
                      onClick={() => updateOrderStatus(selectedOrder.id, 'processing')}
                      className="action-btn process-btn"
                    >
                      Start Processing
                    </button>
                  )}
                  
                  {selectedOrder.status === 'processing' && (
                    <button
                      onClick={() => updateOrderStatus(selectedOrder.id, 'shipped')}
                      className="action-btn ship-btn"
                    >
                      Mark as Shipped
                    </button>
                  )}
                  
                  {selectedOrder.status === 'shipped' && (
                    <button
                      onClick={() => updateOrderStatus(selectedOrder.id, 'delivered')}
                      className="action-btn deliver-btn"
                    >
                      Mark as Delivered
                    </button>
                  )}
                  
                  {!['cancelled', 'delivered', 'refunded'].includes(selectedOrder.status) && (
                    <button
                      onClick={() => cancelOrder(selectedOrder.id, 'Customer request')}
                      className="action-btn cancel-btn"
                    >
                      Cancel Order
                    </button>
                  )}
                </div>
              </div>

              {selectedOrder.status_history && selectedOrder.status_history.length > 0 && (
                <div className="status-history">
                  <h4>Status History</h4>
                  {selectedOrder.status_history.map((history) => (
                    <div key={history.id} className="history-item">
                      <div className="history-status">
                        {history.previous_status && (
                          <span className="previous-status">{history.previous_status}</span>
                        )}
                        <span className="arrow">→</span>
                        <span className="current-status">{history.status}</span>
                      </div>
                      <div className="history-date">
                        {formatDate(history.created_at)}
                      </div>
                      {history.notes && (
                        <div className="history-notes">{history.notes}</div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default OrderManagement;