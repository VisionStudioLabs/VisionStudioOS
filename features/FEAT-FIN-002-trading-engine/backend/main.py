#!/usr/bin/env python3
"""
Trading Engine & Order Matching System
High-performance order execution with microsecond latency
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, String, Integer, Numeric, DateTime, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Set
from datetime import datetime
from enum import Enum
from decimal import Decimal
import asyncio
import uuid
import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://vision:vision2026@localhost/trading")
engine = create_engine(DATABASE_URL, pool_size=20, max_overflow=40)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Enums
class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    OPEN = "OPEN"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"

class TimeInForce(str, Enum):
    GTC = "GTC"  # Good Till Cancel
    IOC = "IOC"  # Immediate or Cancel
    FOK = "FOK"  # Fill or Kill
    DAY = "DAY"  # Day order

# Database Models
class Order(Base):
    __tablename__ = "orders"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    side = Column(SQLEnum(OrderSide), nullable=False)
    order_type = Column(SQLEnum(OrderType), nullable=False)
    price = Column(Numeric(18, 8))
    quantity = Column(Numeric(18, 8), nullable=False)
    filled_quantity = Column(Numeric(18, 8), default=0)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING, index=True)
    time_in_force = Column(SQLEnum(TimeInForce), default=TimeInForce.GTC)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow)

class Trade(Base):
    __tablename__ = "trades"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    symbol = Column(String(20), nullable=False, index=True)
    buy_order_id = Column(String(36), nullable=False)
    sell_order_id = Column(String(36), nullable=False)
    price = Column(Numeric(18, 8), nullable=False)
    quantity = Column(Numeric(18, 8), nullable=False)
    buyer_id = Column(String(36), nullable=False)
    seller_id = Column(String(36), nullable=False)
    executed_at = Column(DateTime, default=datetime.utcnow, index=True)

class Position(Base):
    __tablename__ = "positions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    quantity = Column(Numeric(18, 8), default=0)
    average_price = Column(Numeric(18, 8), default=0)
    realized_pnl = Column(Numeric(18, 8), default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)

# Pydantic Models
class OrderRequest(BaseModel):
    user_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    price: Optional[float] = None
    quantity: float
    time_in_force: TimeInForce = TimeInForce.GTC

class OrderResponse(BaseModel):
    id: str
    user_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    price: Optional[float]
    quantity: float
    filled_quantity: float
    status: OrderStatus
    created_at: datetime

# In-Memory Order Book
class OrderBook:
    def __init__(self):
        self.bids: Dict[str, List[Dict]] = {}  # symbol -> list of buy orders
        self.asks: Dict[str, List[Dict]] = {}  # symbol -> list of sell orders
        
    def add_order(self, order: Dict):
        symbol = order['symbol']
        if symbol not in self.bids:
            self.bids[symbol] = []
        if symbol not in self.asks:
            self.asks[symbol] = []
            
        if order['side'] == OrderSide.BUY:
            self.bids[symbol].append(order)
            self.bids[symbol].sort(key=lambda x: (-float(x['price']), x['created_at']))
        else:
            self.asks[symbol].append(order)
            self.asks[symbol].sort(key=lambda x: (float(x['price']), x['created_at']))
    
    def remove_order(self, order_id: str, symbol: str, side: OrderSide):
        if side == OrderSide.BUY:
            self.bids[symbol] = [o for o in self.bids[symbol] if o['id'] != order_id]
        else:
            self.asks[symbol] = [o for o in self.asks[symbol] if o['id'] != order_id]
    
    def get_best_bid(self, symbol: str) -> Optional[Dict]:
        return self.bids.get(symbol, [None])[0]
    
    def get_best_ask(self, symbol: str) -> Optional[Dict]:
        return self.asks.get(symbol, [None])[0]
    
    def get_depth(self, symbol: str, levels: int = 10) -> Dict:
        return {
            'bids': self.bids.get(symbol, [])[:levels],
            'asks': self.asks.get(symbol, [])[:levels]
        }

# Matching Engine
class MatchingEngine:
    def __init__(self, order_book: OrderBook):
        self.order_book = order_book
        
    async def match_order(self, order: Dict, db: Session) -> List[Dict]:
        """Match order against order book, return list of trades"""
        trades = []
        remaining_qty = Decimal(str(order['quantity']))
        
        if order['side'] == OrderSide.BUY:
            # Match against asks
            while remaining_qty > 0 and self.order_book.asks.get(order['symbol']):
                best_ask = self.order_book.get_best_ask(order['symbol'])
                if not best_ask:
                    break
                    
                # Check price match
                if order['order_type'] == OrderType.MARKET or \
                   Decimal(str(order['price'])) >= Decimal(str(best_ask['price'])):
                    # Execute trade
                    trade_qty = min(remaining_qty, Decimal(str(best_ask['quantity'])))
                    trade_price = Decimal(str(best_ask['price']))
                    
                    trade = await self._execute_trade(
                        order, best_ask, trade_price, trade_qty, db
                    )
                    trades.append(trade)
                    
                    remaining_qty -= trade_qty
                    best_ask['quantity'] = float(Decimal(str(best_ask['quantity'])) - trade_qty)
                    
                    if best_ask['quantity'] <= 0:
                        self.order_book.remove_order(
                            best_ask['id'], order['symbol'], OrderSide.SELL
                        )
                else:
                    break
        else:
            # Match against bids
            while remaining_qty > 0 and self.order_book.bids.get(order['symbol']):
                best_bid = self.order_book.get_best_bid(order['symbol'])
                if not best_bid:
                    break
                    
                if order['order_type'] == OrderType.MARKET or \
                   Decimal(str(order['price'])) <= Decimal(str(best_bid['price'])):
                    trade_qty = min(remaining_qty, Decimal(str(best_bid['quantity'])))
                    trade_price = Decimal(str(best_bid['price']))
                    
                    trade = await self._execute_trade(
                        best_bid, order, trade_price, trade_qty, db
                    )
                    trades.append(trade)
                    
                    remaining_qty -= trade_qty
                    best_bid['quantity'] = float(Decimal(str(best_bid['quantity'])) - trade_qty)
                    
                    if best_bid['quantity'] <= 0:
                        self.order_book.remove_order(
                            best_bid['id'], order['symbol'], OrderSide.BUY
                        )
                else:
                    break
        
        # Update order quantity
        order['quantity'] = float(remaining_qty)
        order['filled_quantity'] = float(Decimal(str(order['original_quantity'])) - remaining_qty)
        
        return trades
    
    async def _execute_trade(self, buy_order: Dict, sell_order: Dict, 
                            price: Decimal, quantity: Decimal, db: Session) -> Dict:
        """Execute a trade between two orders"""
        trade = Trade(
            symbol=buy_order['symbol'],
            buy_order_id=buy_order['id'],
            sell_order_id=sell_order['id'],
            price=price,
            quantity=quantity,
            buyer_id=buy_order['user_id'],
            seller_id=sell_order['user_id']
        )
        db.add(trade)
        db.commit()
        
        return {
            'id': trade.id,
            'symbol': trade.symbol,
            'price': float(price),
            'quantity': float(quantity),
            'buyer_id': trade.buyer_id,
            'seller_id': trade.seller_id,
            'executed_at': trade.executed_at
        }

# Global instances
order_book = OrderBook()
matching_engine = MatchingEngine(order_book)

# WebSocket Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, symbol: str):
        await websocket.accept()
        if symbol not in self.active_connections:
            self.active_connections[symbol] = set()
        self.active_connections[symbol].add(websocket)
    
    def disconnect(self, websocket: WebSocket, symbol: str):
        if symbol in self.active_connections:
            self.active_connections[symbol].discard(websocket)
    
    async def broadcast(self, symbol: str, message: dict):
        if symbol in self.active_connections:
            for connection in self.active_connections[symbol]:
                try:
                    await connection.send_json(message)
                except:
                    pass

manager = ConnectionManager()

# FastAPI app
app = FastAPI(title="Trading Engine API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
async def root():
    return {
        "service": "Trading Engine API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.post("/api/orders", response_model=OrderResponse)
async def place_order(order_req: OrderRequest, db: Session = Depends(get_db)):
    """Place a new order"""
    # Create order
    order = Order(
        user_id=order_req.user_id,
        symbol=order_req.symbol,
        side=order_req.side,
        order_type=order_req.order_type,
        price=order_req.price,
        quantity=order_req.quantity,
        time_in_force=order_req.time_in_force,
        status=OrderStatus.OPEN
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    
    # Convert to dict for matching
    order_dict = {
        'id': order.id,
        'user_id': order.user_id,
        'symbol': order.symbol,
        'side': order.side,
        'order_type': order.order_type,
        'price': float(order.price) if order.price else None,
        'quantity': float(order.quantity),
        'original_quantity': float(order.quantity),
        'filled_quantity': 0,
        'created_at': order.created_at
    }
    
    # Try to match
    trades = await matching_engine.match_order(order_dict, db)
    
    # Update order status
    if order_dict['quantity'] == 0:
        order.status = OrderStatus.FILLED
    elif order_dict['filled_quantity'] > 0:
        order.status = OrderStatus.PARTIALLY_FILLED
    
    order.filled_quantity = order_dict['filled_quantity']
    db.commit()
    
    # Add to order book if not fully filled
    if order_dict['quantity'] > 0 and order_req.order_type == OrderType.LIMIT:
        order_book.add_order(order_dict)
    
    # Broadcast updates
    await manager.broadcast(order.symbol, {
        'type': 'order',
        'data': {'id': order.id, 'status': order.status.value}
    })
    
    for trade in trades:
        await manager.broadcast(order.symbol, {
            'type': 'trade',
            'data': trade
        })
    
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        symbol=order.symbol,
        side=order.side,
        order_type=order.order_type,
        price=float(order.price) if order.price else None,
        quantity=float(order.quantity),
        filled_quantity=float(order.filled_quantity),
        status=order.status,
        created_at=order.created_at
    )

@app.get("/api/orders/{order_id}")
async def get_order(order_id: str, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/api/orderbook/{symbol}")
async def get_orderbook(symbol: str, levels: int = 10):
    return order_book.get_depth(symbol, levels)

@app.websocket("/ws/orderbook/{symbol}")
async def websocket_orderbook(websocket: WebSocket, symbol: str):
    await manager.connect(websocket, symbol)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, symbol)

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

if __name__ == "__main__":
    import uvicorn
    Base.metadata.create_all(bind=engine)
    uvicorn.run(app, host="0.0.0.0", port=8003)
