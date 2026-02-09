"""
Order Management Service
Phase 5.0.4: Order Management & Fulfillment
"""

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional, List, Dict
from uuid import UUID

from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, desc

from .models import (
    Order, OrderItem, OrderStatusHistory, Shipment, ShipmentItem,
    OrderStatus, ShipmentStatus
)
from .exceptions import OrderNotFoundError, InvalidOrderStatusError, ShipmentError

class OrderService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_order_from_cart(self, user_id: UUID, cart_id: UUID, 
                              shipping_address: dict, billing_address: Optional[dict] = None,
                              payment_intent_id: Optional[UUID] = None,
                              customer_email: str = None,
                              customer_phone: str = None,
                              shipping_method: str = None,
                              notes: str = None) -> Order:
        """Create order from shopping cart"""
        
        # Get cart items (this would integrate with cart service)
        cart_items = self._get_cart_items(cart_id)
        
        if not cart_items:
            raise ValueError("Cart is empty")
        
        # Calculate totals
        subtotal = sum(item['quantity'] * item['price'] for item in cart_items)
        tax_amount = subtotal * Decimal('0.08')  # 8% tax
        shipping_amount = Decimal('9.99') if subtotal < Decimal('50.00') else Decimal('0.00')
        total_amount = subtotal + tax_amount + shipping_amount
        
        # Generate order number
        order_number = self._generate_order_number()
        
        # Create order
        order = Order(
            order_number=order_number,
            user_id=user_id,
            cart_id=cart_id,
            payment_intent_id=payment_intent_id,
            status=OrderStatus.PENDING,
            subtotal=subtotal,
            tax_amount=tax_amount,
            shipping_amount=shipping_amount,
            total_amount=total_amount,
            
            # Shipping address
            shipping_address_line1=shipping_address.get('line1'),
            shipping_address_line2=shipping_address.get('line2'),
            shipping_city=shipping_address.get('city'),
            shipping_state=shipping_address.get('state'),
            shipping_postal_code=shipping_address.get('postal_code'),
            shipping_country=shipping_address.get('country', 'US'),
            shipping_method=shipping_method,
            
            # Billing address
            billing_address_line1=billing_address.get('line1') if billing_address else shipping_address.get('line1'),
            billing_address_line2=billing_address.get('line2') if billing_address else shipping_address.get('line2'),
            billing_city=billing_address.get('city') if billing_address else shipping_address.get('city'),
            billing_state=billing_address.get('state') if billing_address else shipping_address.get('state'),
            billing_postal_code=billing_address.get('postal_code') if billing_address else shipping_address.get('postal_code'),
            billing_country=billing_address.get('country', 'US') if billing_address else shipping_address.get('country', 'US'),
            
            # Customer info
            customer_email=customer_email,
            customer_phone=customer_phone,
            notes=notes
        )
        
        self.db.add(order)
        self.db.flush()  # Get order ID
        
        # Create order items
        for cart_item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item['product_id'],
                variant_id=cart_item.get('variant_id'),
                quantity=cart_item['quantity'],
                unit_price=cart_item['price'],
                total_price=cart_item['quantity'] * cart_item['price'],
                product_name=cart_item['product_name'],
                product_sku=cart_item.get('product_sku'),
                variant_name=cart_item.get('variant_name')
            )
            self.db.add(order_item)
        
        self.db.commit()
        self.db.refresh(order)
        
        return order
    
    def get_order(self, order_id: UUID, user_id: Optional[UUID] = None) -> Optional[Order]:
        """Get order by ID with optional user filter"""
        query = self.db.query(Order).options(
            joinedload(Order.items),
            joinedload(Order.status_history),
            joinedload(Order.shipments)
        ).filter(Order.id == order_id)
        
        if user_id:
            query = query.filter(Order.user_id == user_id)
        
        return query.first()
    
    def get_orders(self, user_id: Optional[UUID] = None, 
                   status: Optional[str] = None,
                   limit: int = 50, offset: int = 0) -> List[Order]:
        """Get orders with filters"""
        query = self.db.query(Order).options(
            joinedload(Order.items)
        )
        
        if user_id:
            query = query.filter(Order.user_id == user_id)
        
        if status:
            query = query.filter(Order.status == status)
        
        return query.order_by(desc(Order.created_at)).offset(offset).limit(limit).all()
    
    def update_order_status(self, order_id: UUID, new_status: str, 
                           notes: Optional[str] = None,
                           updated_by: Optional[UUID] = None) -> Order:
        """Update order status"""
        order = self.db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            raise OrderNotFoundError("Order not found")
        
        # Validate status transition
        if not self._is_valid_status_transition(order.status, new_status):
            raise InvalidOrderStatusError(f"Cannot change status from {order.status} to {new_status}")
        
        old_status = order.status
        order.status = new_status
        
        # Update timestamps based on status
        if new_status == OrderStatus.SHIPPED:
            order.shipped_at = datetime.utcnow()
        elif new_status == OrderStatus.DELIVERED:
            order.delivered_at = datetime.utcnow()
        
        # Create status history entry (handled by trigger, but we can add notes)
        if notes:
            status_history = OrderStatusHistory(
                order_id=order_id,
                status=new_status,
                previous_status=old_status,
                notes=notes,
                created_by=updated_by
            )
            self.db.add(status_history)
        
        self.db.commit()
        self.db.refresh(order)
        
        return order
    
    def cancel_order(self, order_id: UUID, reason: Optional[str] = None,
                    cancelled_by: Optional[UUID] = None) -> Order:
        """Cancel order"""
        order = self.db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            raise OrderNotFoundError("Order not found")
        
        if order.status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
            raise InvalidOrderStatusError("Cannot cancel shipped or delivered order")
        
        return self.update_order_status(
            order_id=order_id,
            new_status=OrderStatus.CANCELLED,
            notes=reason,
            updated_by=cancelled_by
        )
    
    def create_shipment(self, order_id: UUID, carrier: str, service_type: str,
                       item_quantities: Dict[UUID, int],
                       tracking_number: Optional[str] = None) -> Shipment:
        """Create shipment for order"""
        order = self.db.query(Order).options(joinedload(Order.items)).filter(
            Order.id == order_id
        ).first()
        
        if not order:
            raise OrderNotFoundError("Order not found")
        
        if order.status not in [OrderStatus.CONFIRMED, OrderStatus.PROCESSING]:
            raise InvalidOrderStatusError("Order must be confirmed or processing to create shipment")
        
        # Create shipment
        shipment = Shipment(
            order_id=order_id,
            tracking_number=tracking_number,
            carrier=carrier,
            service_type=service_type,
            status=ShipmentStatus.PENDING,
            
            # Copy shipping address from order
            shipping_address_line1=order.shipping_address_line1,
            shipping_address_line2=order.shipping_address_line2,
            shipping_city=order.shipping_city,
            shipping_state=order.shipping_state,
            shipping_postal_code=order.shipping_postal_code,
            shipping_country=order.shipping_country,
            
            shipping_cost=order.shipping_amount
        )
        
        self.db.add(shipment)
        self.db.flush()
        
        # Add shipment items
        for order_item in order.items:
            if order_item.id in item_quantities:
                quantity = item_quantities[order_item.id]
                if quantity > 0:
                    shipment_item = ShipmentItem(
                        shipment_id=shipment.id,
                        order_item_id=order_item.id,
                        quantity=quantity
                    )
                    self.db.add(shipment_item)
        
        # Update order status to processing if not already
        if order.status == OrderStatus.CONFIRMED:
            order.status = OrderStatus.PROCESSING
        
        self.db.commit()
        self.db.refresh(shipment)
        
        return shipment
    
    def update_shipment_status(self, shipment_id: UUID, new_status: str,
                              tracking_number: Optional[str] = None) -> Shipment:
        """Update shipment status"""
        shipment = self.db.query(Shipment).filter(Shipment.id == shipment_id).first()
        
        if not shipment:
            raise ShipmentError("Shipment not found")
        
        shipment.status = new_status
        
        if tracking_number:
            shipment.tracking_number = tracking_number
        
        # Update timestamps
        if new_status == ShipmentStatus.SHIPPED:
            shipment.shipped_at = datetime.utcnow()
            shipment.estimated_delivery = datetime.utcnow() + timedelta(days=3)
            
            # Update order status
            order = self.db.query(Order).filter(Order.id == shipment.order_id).first()
            if order and order.status != OrderStatus.SHIPPED:
                order.status = OrderStatus.SHIPPED
                order.shipped_at = datetime.utcnow()
        
        elif new_status == ShipmentStatus.DELIVERED:
            shipment.delivered_at = datetime.utcnow()
            
            # Check if all shipments are delivered
            order = self.db.query(Order).filter(Order.id == shipment.order_id).first()
            if order:
                all_delivered = all(
                    s.status == ShipmentStatus.DELIVERED 
                    for s in order.shipments
                )
                if all_delivered:
                    order.status = OrderStatus.DELIVERED
                    order.delivered_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(shipment)
        
        return shipment
    
    def get_order_analytics(self, user_id: Optional[UUID] = None,
                           start_date: Optional[datetime] = None,
                           end_date: Optional[datetime] = None) -> Dict:
        """Get order analytics"""
        query = self.db.query(Order)
        
        if user_id:
            query = query.filter(Order.user_id == user_id)
        
        if start_date:
            query = query.filter(Order.created_at >= start_date)
        
        if end_date:
            query = query.filter(Order.created_at <= end_date)
        
        orders = query.all()
        
        total_orders = len(orders)
        total_revenue = sum(order.total_amount for order in orders)
        
        status_counts = {}
        for order in orders:
            status_counts[order.status] = status_counts.get(order.status, 0) + 1
        
        return {
            "total_orders": total_orders,
            "total_revenue": float(total_revenue),
            "average_order_value": float(total_revenue / total_orders) if total_orders > 0 else 0,
            "status_breakdown": status_counts
        }
    
    def _get_cart_items(self, cart_id: UUID) -> List[Dict]:
        """Mock function to get cart items - would integrate with cart service"""
        # This would typically call the cart service
        return [
            {
                'product_id': UUID('550e8400-e29b-41d4-a716-446655440010'),
                'variant_id': None,
                'quantity': 2,
                'price': Decimal('29.99'),
                'product_name': 'Sample Product 1',
                'product_sku': 'SKU001'
            },
            {
                'product_id': UUID('550e8400-e29b-41d4-a716-446655440011'),
                'variant_id': None,
                'quantity': 1,
                'price': Decimal('19.99'),
                'product_name': 'Sample Product 2',
                'product_sku': 'SKU002'
            }
        ]
    
    def _generate_order_number(self) -> str:
        """Generate unique order number"""
        from datetime import date
        today = date.today().strftime('%Y%m%d')
        
        # Get count of orders today
        count = self.db.query(Order).filter(
            Order.created_at >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        ).count()
        
        return f"{today}-{count + 1:04d}"
    
    def _is_valid_status_transition(self, current_status: str, new_status: str) -> bool:
        """Validate status transition"""
        valid_transitions = {
            OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
            OrderStatus.CONFIRMED: [OrderStatus.PROCESSING, OrderStatus.CANCELLED],
            OrderStatus.PROCESSING: [OrderStatus.SHIPPED, OrderStatus.CANCELLED],
            OrderStatus.SHIPPED: [OrderStatus.DELIVERED],
            OrderStatus.DELIVERED: [OrderStatus.REFUNDED],
            OrderStatus.CANCELLED: [],
            OrderStatus.REFUNDED: []
        }
        
        return new_status in valid_transitions.get(current_status, [])