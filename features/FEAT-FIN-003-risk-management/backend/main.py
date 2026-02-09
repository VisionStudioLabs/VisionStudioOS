#!/usr/bin/env python3
"""
Risk Management System
Pre-trade risk checks, position limits, and circuit breakers
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, String, Numeric, DateTime, Boolean, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime
from decimal import Decimal
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://vision:vision2026@localhost/trading")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class RiskLimit(Base):
    __tablename__ = "risk_limits"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    symbol = Column(String(20))
    max_position_size = Column(Numeric(18, 8))
    max_order_size = Column(Numeric(18, 8))
    max_daily_loss = Column(Numeric(18, 2))
    max_leverage = Column(Numeric(5, 2))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class RiskViolation(Base):
    __tablename__ = "risk_violations"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    violation_type = Column(String(50))
    description = Column(String(500))
    severity = Column(String(20))
    order_id = Column(String(36))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

class CircuitBreaker(Base):
    __tablename__ = "circuit_breakers"
    
    id = Column(String(36), primary_key=True)
    symbol = Column(String(20), nullable=False, index=True)
    trigger_type = Column(String(50))
    threshold_value = Column(Numeric(18, 8))
    duration_seconds = Column(Integer)
    is_active = Column(Boolean, default=True)
    triggered_at = Column(DateTime)
    expires_at = Column(DateTime)

class MarginRequirement(Base):
    __tablename__ = "margin_requirements"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    symbol = Column(String(20))
    initial_margin = Column(Numeric(18, 8))
    maintenance_margin = Column(Numeric(18, 8))
    current_margin = Column(Numeric(18, 8))
    margin_call_level = Column(Numeric(18, 8))
    updated_at = Column(DateTime, default=datetime.utcnow)

# Pydantic Models
class RiskCheckRequest(BaseModel):
    user_id: str
    symbol: str
    side: str
    quantity: float
    price: Optional[float] = None

class RiskCheckResponse(BaseModel):
    approved: bool
    reason: Optional[str] = None
    violations: list = []

# Risk Management Engine
class RiskManager:
    def __init__(self, db: Session):
        self.db = db
    
    def check_order(self, request: RiskCheckRequest) -> RiskCheckResponse:
        """Comprehensive pre-trade risk check"""
        violations = []
        
        # Check position limits
        if not self._check_position_limit(request):
            violations.append("Position limit exceeded")
        
        # Check order size
        if not self._check_order_size(request):
            violations.append("Order size exceeds limit")
        
        # Check daily loss limit
        if not self._check_daily_loss(request):
            violations.append("Daily loss limit reached")
        
        # Check margin requirements
        if not self._check_margin(request):
            violations.append("Insufficient margin")
        
        # Check circuit breakers
        if not self._check_circuit_breaker(request):
            violations.append("Circuit breaker active")
        
        approved = len(violations) == 0
        
        if not approved:
            self._log_violation(request, violations)
        
        return RiskCheckResponse(
            approved=approved,
            reason="; ".join(violations) if violations else None,
            violations=violations
        )
    
    def _check_position_limit(self, request: RiskCheckRequest) -> bool:
        limit = self.db.query(RiskLimit).filter(
            RiskLimit.user_id == request.user_id,
            RiskLimit.symbol == request.symbol,
            RiskLimit.is_active == True
        ).first()
        
        if not limit:
            return True
        
        # Get current position
        from sqlalchemy import text
        result = self.db.execute(
            text("SELECT COALESCE(SUM(quantity), 0) FROM positions WHERE user_id = :user_id AND symbol = :symbol"),
            {"user_id": request.user_id, "symbol": request.symbol}
        ).scalar()
        
        current_position = Decimal(str(result or 0))
        new_position = current_position + Decimal(str(request.quantity))
        
        return abs(new_position) <= limit.max_position_size
    
    def _check_order_size(self, request: RiskCheckRequest) -> bool:
        limit = self.db.query(RiskLimit).filter(
            RiskLimit.user_id == request.user_id,
            RiskLimit.is_active == True
        ).first()
        
        if not limit or not limit.max_order_size:
            return True
        
        return Decimal(str(request.quantity)) <= limit.max_order_size
    
    def _check_daily_loss(self, request: RiskCheckRequest) -> bool:
        # Simplified: check if user has exceeded daily loss limit
        return True  # Implement actual P&L calculation
    
    def _check_margin(self, request: RiskCheckRequest) -> bool:
        margin = self.db.query(MarginRequirement).filter(
            MarginRequirement.user_id == request.user_id,
            MarginRequirement.symbol == request.symbol
        ).first()
        
        if not margin:
            return True
        
        return margin.current_margin >= margin.maintenance_margin
    
    def _check_circuit_breaker(self, request: RiskCheckRequest) -> bool:
        breaker = self.db.query(CircuitBreaker).filter(
            CircuitBreaker.symbol == request.symbol,
            CircuitBreaker.is_active == True,
            CircuitBreaker.expires_at > datetime.utcnow()
        ).first()
        
        return breaker is None
    
    def _log_violation(self, request: RiskCheckRequest, violations: list):
        import uuid
        violation = RiskViolation(
            id=str(uuid.uuid4()),
            user_id=request.user_id,
            violation_type="PRE_TRADE_CHECK",
            description="; ".join(violations),
            severity="HIGH"
        )
        self.db.add(violation)
        self.db.commit()

# FastAPI app
app = FastAPI(title="Risk Management API", version="1.0.0")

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
    return {"service": "Risk Management API", "version": "1.0.0", "status": "operational"}

@app.post("/api/risk/check", response_model=RiskCheckResponse)
async def check_risk(request: RiskCheckRequest, db: Session = Depends(get_db)):
    """Pre-trade risk check"""
    risk_manager = RiskManager(db)
    return risk_manager.check_order(request)

@app.post("/api/risk/limits")
async def set_risk_limit(
    user_id: str,
    symbol: str,
    max_position_size: float,
    max_order_size: float,
    max_daily_loss: float,
    db: Session = Depends(get_db)
):
    """Set risk limits for user"""
    import uuid
    limit = RiskLimit(
        id=str(uuid.uuid4()),
        user_id=user_id,
        symbol=symbol,
        max_position_size=max_position_size,
        max_order_size=max_order_size,
        max_daily_loss=max_daily_loss,
        max_leverage=10.0
    )
    db.add(limit)
    db.commit()
    return {"status": "success", "limit_id": limit.id}

@app.get("/api/risk/violations/{user_id}")
async def get_violations(user_id: str, db: Session = Depends(get_db)):
    """Get risk violations for user"""
    violations = db.query(RiskViolation).filter(
        RiskViolation.user_id == user_id
    ).order_by(RiskViolation.created_at.desc()).limit(100).all()
    
    return {
        "user_id": user_id,
        "count": len(violations),
        "violations": [
            {
                "id": v.id,
                "type": v.violation_type,
                "description": v.description,
                "severity": v.severity,
                "created_at": v.created_at
            }
            for v in violations
        ]
    }

@app.post("/api/risk/circuit-breaker")
async def trigger_circuit_breaker(
    symbol: str,
    trigger_type: str,
    threshold_value: float,
    duration_seconds: int,
    db: Session = Depends(get_db)
):
    """Trigger circuit breaker"""
    import uuid
    from datetime import timedelta
    
    breaker = CircuitBreaker(
        id=str(uuid.uuid4()),
        symbol=symbol,
        trigger_type=trigger_type,
        threshold_value=threshold_value,
        duration_seconds=duration_seconds,
        triggered_at=datetime.utcnow(),
        expires_at=datetime.utcnow() + timedelta(seconds=duration_seconds)
    )
    db.add(breaker)
    db.commit()
    
    return {"status": "circuit_breaker_triggered", "breaker_id": breaker.id}

@app.get("/api/risk/margin/{user_id}")
async def get_margin_status(user_id: str, db: Session = Depends(get_db)):
    """Get margin status"""
    margins = db.query(MarginRequirement).filter(
        MarginRequirement.user_id == user_id
    ).all()
    
    return {
        "user_id": user_id,
        "margins": [
            {
                "symbol": m.symbol,
                "current_margin": float(m.current_margin),
                "maintenance_margin": float(m.maintenance_margin),
                "margin_call": float(m.current_margin) < float(m.maintenance_margin)
            }
            for m in margins
        ]
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

if __name__ == "__main__":
    import uvicorn
    Base.metadata.create_all(bind=engine)
    uvicorn.run(app, host="0.0.0.0", port=8004)
