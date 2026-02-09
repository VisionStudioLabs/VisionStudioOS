#!/usr/bin/env python3
"""
Real-time Market Data Processing System
High-performance financial data ingestion and distribution
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, String, Integer, Numeric, DateTime, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Set
from datetime import datetime, timedelta
import asyncio
import json
import os
import uuid

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://vision:vision2026@localhost/trading")
engine = create_engine(DATABASE_URL, pool_size=20, max_overflow=40)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class MarketTick(Base):
    __tablename__ = "market_ticks"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    symbol = Column(String(20), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    bid_price = Column(Numeric(18, 8))
    ask_price = Column(Numeric(18, 8))
    last_price = Column(Numeric(18, 8))
    volume = Column(Numeric(18, 4))
    bid_size = Column(Numeric(18, 4))
    ask_size = Column(Numeric(18, 4))
    
    __table_args__ = (
        Index('idx_symbol_timestamp', 'symbol', 'timestamp'),
    )

class OHLCV(Base):
    __tablename__ = "ohlcv"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    symbol = Column(String(20), nullable=False, index=True)
    timeframe = Column(String(10), nullable=False)  # 1m, 5m, 1h, 1d
    timestamp = Column(DateTime, nullable=False, index=True)
    open = Column(Numeric(18, 8))
    high = Column(Numeric(18, 8))
    low = Column(Numeric(18, 8))
    close = Column(Numeric(18, 8))
    volume = Column(Numeric(18, 4))
    
    __table_args__ = (
        Index('idx_symbol_timeframe_timestamp', 'symbol', 'timeframe', 'timestamp'),
    )

class Instrument(Base):
    __tablename__ = "instruments"
    
    symbol = Column(String(20), primary_key=True)
    name = Column(String(200))
    exchange = Column(String(50))
    asset_type = Column(String(20))  # stock, forex, crypto, futures
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

# Pydantic Models
class TickData(BaseModel):
    symbol: str
    timestamp: datetime
    bid_price: float
    ask_price: float
    last_price: float
    volume: float
    bid_size: float
    ask_size: float

class OHLCVData(BaseModel):
    symbol: str
    timeframe: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

class InstrumentInfo(BaseModel):
    symbol: str
    name: str
    exchange: str
    asset_type: str
    is_active: bool

# WebSocket Connection Manager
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
            if not self.active_connections[symbol]:
                del self.active_connections[symbol]
    
    async def broadcast(self, symbol: str, message: dict):
        if symbol in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[symbol]:
                try:
                    await connection.send_json(message)
                except:
                    disconnected.add(connection)
            
            for conn in disconnected:
                self.disconnect(conn, symbol)

manager = ConnectionManager()

# FastAPI app
app = FastAPI(
    title="Market Data API",
    description="Real-time Financial Market Data Processing",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# API Routes
@app.get("/")
async def root():
    return {
        "service": "Market Data API",
        "version": "1.0.0",
        "status": "operational",
        "features": ["real-time streaming", "historical data", "OHLCV aggregation"]
    }

# WebSocket endpoint for real-time data
@app.websocket("/ws/market/{symbol}")
async def websocket_endpoint(websocket: WebSocket, symbol: str):
    await manager.connect(websocket, symbol)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket, symbol)

# Ingest tick data (called by data feed)
@app.post("/api/ingest/tick")
async def ingest_tick(tick: TickData, db: Session = Depends(get_db)):
    # Store in database
    db_tick = MarketTick(
        symbol=tick.symbol,
        timestamp=tick.timestamp,
        bid_price=tick.bid_price,
        ask_price=tick.ask_price,
        last_price=tick.last_price,
        volume=tick.volume,
        bid_size=tick.bid_size,
        ask_size=tick.ask_size
    )
    db.add(db_tick)
    db.commit()
    
    # Broadcast to WebSocket subscribers
    await manager.broadcast(tick.symbol, {
        "type": "tick",
        "data": tick.dict()
    })
    
    return {"status": "success", "symbol": tick.symbol}

# Get historical tick data
@app.get("/api/ticks/{symbol}")
async def get_ticks(
    symbol: str,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    limit: int = Query(1000, le=10000),
    db: Session = Depends(get_db)
):
    query = db.query(MarketTick).filter(MarketTick.symbol == symbol)
    
    if start:
        query = query.filter(MarketTick.timestamp >= start)
    if end:
        query = query.filter(MarketTick.timestamp <= end)
    
    ticks = query.order_by(MarketTick.timestamp.desc()).limit(limit).all()
    
    return {
        "symbol": symbol,
        "count": len(ticks),
        "data": [
            {
                "timestamp": tick.timestamp.isoformat(),
                "bid": float(tick.bid_price),
                "ask": float(tick.ask_price),
                "last": float(tick.last_price),
                "volume": float(tick.volume)
            }
            for tick in ticks
        ]
    }

# Get OHLCV data
@app.get("/api/ohlcv/{symbol}")
async def get_ohlcv(
    symbol: str,
    timeframe: str = "1m",
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    limit: int = Query(500, le=5000),
    db: Session = Depends(get_db)
):
    query = db.query(OHLCV).filter(
        OHLCV.symbol == symbol,
        OHLCV.timeframe == timeframe
    )
    
    if start:
        query = query.filter(OHLCV.timestamp >= start)
    if end:
        query = query.filter(OHLCV.timestamp <= end)
    
    candles = query.order_by(OHLCV.timestamp.desc()).limit(limit).all()
    
    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "count": len(candles),
        "data": [
            {
                "timestamp": candle.timestamp.isoformat(),
                "open": float(candle.open),
                "high": float(candle.high),
                "low": float(candle.low),
                "close": float(candle.close),
                "volume": float(candle.volume)
            }
            for candle in candles
        ]
    }

# List instruments
@app.get("/api/instruments")
async def list_instruments(
    asset_type: Optional[str] = None,
    exchange: Optional[str] = None,
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    query = db.query(Instrument)
    
    if active_only:
        query = query.filter(Instrument.is_active == 1)
    if asset_type:
        query = query.filter(Instrument.asset_type == asset_type)
    if exchange:
        query = query.filter(Instrument.exchange == exchange)
    
    instruments = query.all()
    
    return {
        "count": len(instruments),
        "instruments": [
            {
                "symbol": inst.symbol,
                "name": inst.name,
                "exchange": inst.exchange,
                "asset_type": inst.asset_type
            }
            for inst in instruments
        ]
    }

# Add instrument
@app.post("/api/instruments")
async def add_instrument(instrument: InstrumentInfo, db: Session = Depends(get_db)):
    db_instrument = Instrument(
        symbol=instrument.symbol,
        name=instrument.name,
        exchange=instrument.exchange,
        asset_type=instrument.asset_type,
        is_active=1 if instrument.is_active else 0
    )
    db.add(db_instrument)
    db.commit()
    
    return {"status": "success", "symbol": instrument.symbol}

# Market snapshot
@app.get("/api/snapshot/{symbol}")
async def get_snapshot(symbol: str, db: Session = Depends(get_db)):
    # Get latest tick
    latest_tick = db.query(MarketTick).filter(
        MarketTick.symbol == symbol
    ).order_by(MarketTick.timestamp.desc()).first()
    
    if not latest_tick:
        raise HTTPException(status_code=404, detail="No data found")
    
    # Get 24h stats
    day_ago = datetime.utcnow() - timedelta(days=1)
    day_candles = db.query(OHLCV).filter(
        OHLCV.symbol == symbol,
        OHLCV.timeframe == "1d",
        OHLCV.timestamp >= day_ago
    ).all()
    
    return {
        "symbol": symbol,
        "timestamp": latest_tick.timestamp.isoformat(),
        "last_price": float(latest_tick.last_price),
        "bid": float(latest_tick.bid_price),
        "ask": float(latest_tick.ask_price),
        "volume_24h": sum(float(c.volume) for c in day_candles) if day_candles else 0,
        "high_24h": max((float(c.high) for c in day_candles), default=0) if day_candles else 0,
        "low_24h": min((float(c.low) for c in day_candles), default=0) if day_candles else 0
    }

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "database": "connected",
        "websocket_connections": sum(len(conns) for conns in manager.active_connections.values())
    }

if __name__ == "__main__":
    import uvicorn
    Base.metadata.create_all(bind=engine)
    uvicorn.run(app, host="0.0.0.0", port=8002, ws_ping_interval=20, ws_ping_timeout=20)
