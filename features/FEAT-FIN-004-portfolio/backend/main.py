#!/usr/bin/env python3
"""
Portfolio Management System
Position tracking, P&L calculation, and performance analytics
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, String, Numeric, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
from decimal import Decimal
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://vision:vision2026@localhost/trading")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class Portfolio(Base):
    __tablename__ = "portfolios"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, unique=True, index=True)
    total_value = Column(Numeric(18, 2), default=0)
    cash_balance = Column(Numeric(18, 2), default=0)
    invested_value = Column(Numeric(18, 2), default=0)
    total_pnl = Column(Numeric(18, 2), default=0)
    daily_pnl = Column(Numeric(18, 2), default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)

class PortfolioPosition(Base):
    __tablename__ = "portfolio_positions"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    symbol = Column(String(20), nullable=False)
    quantity = Column(Numeric(18, 8), default=0)
    average_price = Column(Numeric(18, 8), default=0)
    current_price = Column(Numeric(18, 8), default=0)
    market_value = Column(Numeric(18, 2), default=0)
    unrealized_pnl = Column(Numeric(18, 2), default=0)
    realized_pnl = Column(Numeric(18, 2), default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)

class PerformanceMetric(Base):
    __tablename__ = "performance_metrics"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    portfolio_value = Column(Numeric(18, 2))
    daily_return = Column(Numeric(10, 6))
    cumulative_return = Column(Numeric(10, 6))
    sharpe_ratio = Column(Numeric(10, 4))
    max_drawdown = Column(Numeric(10, 6))

# Pydantic Models
class PortfolioSummary(BaseModel):
    user_id: str
    total_value: float
    cash_balance: float
    invested_value: float
    total_pnl: float
    daily_pnl: float
    positions_count: int

class PositionDetail(BaseModel):
    symbol: str
    quantity: float
    average_price: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    pnl_percentage: float

# Portfolio Manager
class PortfolioManager:
    def __init__(self, db: Session):
        self.db = db
    
    def get_portfolio(self, user_id: str) -> PortfolioSummary:
        """Get portfolio summary"""
        portfolio = self.db.query(Portfolio).filter(
            Portfolio.user_id == user_id
        ).first()
        
        if not portfolio:
            portfolio = self._create_portfolio(user_id)
        
        positions_count = self.db.query(PortfolioPosition).filter(
            PortfolioPosition.user_id == user_id,
            PortfolioPosition.quantity != 0
        ).count()
        
        return PortfolioSummary(
            user_id=user_id,
            total_value=float(portfolio.total_value),
            cash_balance=float(portfolio.cash_balance),
            invested_value=float(portfolio.invested_value),
            total_pnl=float(portfolio.total_pnl),
            daily_pnl=float(portfolio.daily_pnl),
            positions_count=positions_count
        )
    
    def get_positions(self, user_id: str) -> List[PositionDetail]:
        """Get all positions"""
        positions = self.db.query(PortfolioPosition).filter(
            PortfolioPosition.user_id == user_id,
            PortfolioPosition.quantity != 0
        ).all()
        
        return [
            PositionDetail(
                symbol=p.symbol,
                quantity=float(p.quantity),
                average_price=float(p.average_price),
                current_price=float(p.current_price),
                market_value=float(p.market_value),
                unrealized_pnl=float(p.unrealized_pnl),
                pnl_percentage=float(p.unrealized_pnl / (p.average_price * p.quantity) * 100) if p.quantity else 0
            )
            for p in positions
        ]
    
    def update_position(self, user_id: str, symbol: str, quantity: Decimal, price: Decimal):
        """Update position after trade"""
        position = self.db.query(PortfolioPosition).filter(
            PortfolioPosition.user_id == user_id,
            PortfolioPosition.symbol == symbol
        ).first()
        
        if not position:
            import uuid
            position = PortfolioPosition(
                id=str(uuid.uuid4()),
                user_id=user_id,
                symbol=symbol,
                quantity=0,
                average_price=0
            )
            self.db.add(position)
        
        # Update average price
        old_quantity = position.quantity
        new_quantity = old_quantity + quantity
        
        if new_quantity != 0:
            position.average_price = (
                (old_quantity * position.average_price + quantity * price) / new_quantity
            )
        
        position.quantity = new_quantity
        position.updated_at = datetime.utcnow()
        
        self.db.commit()
    
    def calculate_pnl(self, user_id: str) -> Dict:
        """Calculate P&L"""
        positions = self.db.query(PortfolioPosition).filter(
            PortfolioPosition.user_id == user_id
        ).all()
        
        total_unrealized = sum(float(p.unrealized_pnl) for p in positions)
        total_realized = sum(float(p.realized_pnl) for p in positions)
        
        return {
            "unrealized_pnl": total_unrealized,
            "realized_pnl": total_realized,
            "total_pnl": total_unrealized + total_realized
        }
    
    def _create_portfolio(self, user_id: str) -> Portfolio:
        import uuid
        portfolio = Portfolio(
            id=str(uuid.uuid4()),
            user_id=user_id,
            cash_balance=100000.0  # Initial balance
        )
        self.db.add(portfolio)
        self.db.commit()
        return portfolio

# FastAPI app
app = FastAPI(title="Portfolio Management API", version="1.0.0")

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
    return {"service": "Portfolio Management API", "version": "1.0.0", "status": "operational"}

@app.get("/api/portfolio/{user_id}", response_model=PortfolioSummary)
async def get_portfolio(user_id: str, db: Session = Depends(get_db)):
    """Get portfolio summary"""
    manager = PortfolioManager(db)
    return manager.get_portfolio(user_id)

@app.get("/api/portfolio/{user_id}/positions", response_model=List[PositionDetail])
async def get_positions(user_id: str, db: Session = Depends(get_db)):
    """Get all positions"""
    manager = PortfolioManager(db)
    return manager.get_positions(user_id)

@app.get("/api/portfolio/{user_id}/pnl")
async def get_pnl(user_id: str, db: Session = Depends(get_db)):
    """Get P&L summary"""
    manager = PortfolioManager(db)
    return manager.calculate_pnl(user_id)

@app.get("/api/portfolio/{user_id}/performance")
async def get_performance(
    user_id: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """Get performance metrics"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    metrics = db.query(PerformanceMetric).filter(
        PerformanceMetric.user_id == user_id,
        PerformanceMetric.date >= start_date
    ).order_by(PerformanceMetric.date).all()
    
    return {
        "user_id": user_id,
        "period_days": days,
        "metrics": [
            {
                "date": m.date.isoformat(),
                "portfolio_value": float(m.portfolio_value),
                "daily_return": float(m.daily_return),
                "cumulative_return": float(m.cumulative_return)
            }
            for m in metrics
        ]
    }

@app.post("/api/portfolio/{user_id}/update")
async def update_position(
    user_id: str,
    symbol: str,
    quantity: float,
    price: float,
    db: Session = Depends(get_db)
):
    """Update position after trade"""
    manager = PortfolioManager(db)
    manager.update_position(user_id, symbol, Decimal(str(quantity)), Decimal(str(price)))
    return {"status": "success"}

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

if __name__ == "__main__":
    import uvicorn
    Base.metadata.create_all(bind=engine)
    uvicorn.run(app, host="0.0.0.0", port=8005)
