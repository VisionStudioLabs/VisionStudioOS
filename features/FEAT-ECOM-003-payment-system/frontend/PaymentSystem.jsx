import React, { useState, useEffect } from 'react';
import { loadStripe } from '@stripe/stripe-js';
import {
  Elements,
  CardElement,
  useStripe,
  useElements
} from '@stripe/react-stripe-js';
import axios from 'axios';
import './PaymentSystem.css';

const API_BASE_URL = 'http://localhost:8001/api/payment';

// Initialize Stripe
const stripePromise = loadStripe('pk_test_51234567890'); // Replace with actual publishable key

const PaymentForm = ({ amount, onPaymentSuccess, onPaymentError }) => {
  const stripe = useStripe();
  const elements = useElements();
  const [processing, setProcessing] = useState(false);
  const [paymentMethods, setPaymentMethods] = useState([]);
  const [selectedMethod, setSelectedMethod] = useState(null);
  const [clientSecret, setClientSecret] = useState('');

  useEffect(() => {
    loadPaymentMethods();
    createPaymentIntent();
  }, [amount]);

  const loadPaymentMethods = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/methods`);
      setPaymentMethods(response.data);
    } catch (error) {
      console.error('Error loading payment methods:', error);
    }
  };

  const createPaymentIntent = async () => {
    try {
      const response = await axios.post(`${API_BASE_URL}/intents`, {
        amount: amount,
        currency: 'USD'
      });
      setClientSecret(response.data.client_secret);
    } catch (error) {
      console.error('Error creating payment intent:', error);
      onPaymentError('Failed to initialize payment');
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!stripe || !elements) {
      return;
    }

    setProcessing(true);

    try {
      const cardElement = elements.getElement(CardElement);

      if (selectedMethod) {
        // Use existing payment method
        const { error, paymentIntent } = await stripe.confirmCardPayment(clientSecret, {
          payment_method: selectedMethod.stripe_payment_method_id
        });

        if (error) {
          onPaymentError(error.message);
        } else if (paymentIntent.status === 'succeeded') {
          onPaymentSuccess(paymentIntent);
        }
      } else {
        // Create new payment method and confirm
        const { error, paymentIntent } = await stripe.confirmCardPayment(clientSecret, {
          payment_method: {
            card: cardElement,
            billing_details: {
              name: 'Customer Name', // Replace with actual customer data
            },
          }
        });

        if (error) {
          onPaymentError(error.message);
        } else if (paymentIntent.status === 'succeeded') {
          onPaymentSuccess(paymentIntent);
        }
      }
    } catch (error) {
      onPaymentError('Payment processing failed');
    } finally {
      setProcessing(false);
    }
  };

  const addPaymentMethod = async () => {
    if (!stripe || !elements) return;

    const cardElement = elements.getElement(CardElement);

    const { error, paymentMethod } = await stripe.createPaymentMethod({
      type: 'card',
      card: cardElement,
    });

    if (error) {
      onPaymentError(error.message);
      return;
    }

    try {
      await axios.post(`${API_BASE_URL}/methods`, {
        stripe_payment_method_id: paymentMethod.id,
        is_default: paymentMethods.length === 0
      });
      
      await loadPaymentMethods();
      onPaymentSuccess({ message: 'Payment method added successfully' });
    } catch (error) {
      onPaymentError('Failed to save payment method');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="payment-form">
      <div className="payment-amount">
        <h3>Payment Amount: ${amount}</h3>
      </div>

      {paymentMethods.length > 0 && (
        <div className="saved-methods">
          <h4>Saved Payment Methods</h4>
          {paymentMethods.map((method) => (
            <div key={method.id} className="payment-method-option">
              <label>
                <input
                  type="radio"
                  name="paymentMethod"
                  value={method.id}
                  onChange={() => setSelectedMethod(method)}
                />
                {method.card_brand?.toUpperCase()} **** {method.card_last4}
                {method.is_default && <span className="default-badge">Default</span>}
              </label>
            </div>
          ))}
          <div className="payment-method-option">
            <label>
              <input
                type="radio"
                name="paymentMethod"
                value="new"
                onChange={() => setSelectedMethod(null)}
              />
              Use new card
            </label>
          </div>
        </div>
      )}

      {!selectedMethod && (
        <div className="card-element-container">
          <CardElement
            options={{
              style: {
                base: {
                  fontSize: '16px',
                  color: '#424770',
                  '::placeholder': {
                    color: '#aab7c4',
                  },
                },
                invalid: {
                  color: '#9e2146',
                },
              },
            }}
          />
        </div>
      )}

      <div className="payment-actions">
        <button
          type="submit"
          disabled={!stripe || processing}
          className="pay-button"
        >
          {processing ? 'Processing...' : `Pay $${amount}`}
        </button>

        {!selectedMethod && (
          <button
            type="button"
            onClick={addPaymentMethod}
            disabled={!stripe || processing}
            className="save-method-button"
          >
            Save Payment Method
          </button>
        )}
      </div>
    </form>
  );
};

const PaymentSystem = () => {
  const [amount, setAmount] = useState(99.99);
  const [paymentStatus, setPaymentStatus] = useState(null);
  const [error, setError] = useState(null);

  const handlePaymentSuccess = (result) => {
    setPaymentStatus('success');
    setError(null);
    console.log('Payment successful:', result);
  };

  const handlePaymentError = (errorMessage) => {
    setError(errorMessage);
    setPaymentStatus('error');
  };

  const resetPayment = () => {
    setPaymentStatus(null);
    setError(null);
  };

  return (
    <div className="payment-system">
      <div className="payment-container">
        <h2>Payment Processing</h2>
        
        {paymentStatus === 'success' && (
          <div className="success-message">
            <h3>✅ Payment Successful!</h3>
            <p>Your payment has been processed successfully.</p>
            <button onClick={resetPayment} className="reset-button">
              Make Another Payment
            </button>
          </div>
        )}

        {paymentStatus === 'error' && (
          <div className="error-message">
            <h3>❌ Payment Failed</h3>
            <p>{error}</p>
            <button onClick={resetPayment} className="reset-button">
              Try Again
            </button>
          </div>
        )}

        {!paymentStatus && (
          <>
            <div className="amount-selector">
              <label>
                Amount: $
                <input
                  type="number"
                  value={amount}
                  onChange={(e) => setAmount(parseFloat(e.target.value) || 0)}
                  min="0.50"
                  step="0.01"
                  className="amount-input"
                />
              </label>
            </div>

            <Elements stripe={stripePromise}>
              <PaymentForm
                amount={amount}
                onPaymentSuccess={handlePaymentSuccess}
                onPaymentError={handlePaymentError}
              />
            </Elements>

            <div className="test-cards">
              <h4>Test Cards (Development)</h4>
              <div className="test-card-list">
                <div className="test-card">
                  <strong>4242 4242 4242 4242</strong> - Visa (Success)
                </div>
                <div className="test-card">
                  <strong>4000 0000 0000 0002</strong> - Visa (Declined)
                </div>
                <div className="test-card">
                  <strong>4000 0000 0000 9995</strong> - Visa (Insufficient funds)
                </div>
                <div className="test-card">
                  <strong>5555 5555 5555 4444</strong> - Mastercard (Success)
                </div>
              </div>
              <p className="test-note">
                Use any future expiry date and any 3-digit CVC.
              </p>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default PaymentSystem;