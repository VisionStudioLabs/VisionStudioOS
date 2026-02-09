"""
Payment System FastAPI Application
Phase 5.0.3: Payment Processing (Stripe Integration)
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from .routes import router as payment_router
from .database import create_tables
from .exceptions import PaymentError, StripeError

# Create FastAPI app
app = FastAPI(
    title="Payment Processing API",
    description="E-commerce Payment System with Stripe Integration",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(payment_router)

# Exception handlers
@app.exception_handler(PaymentError)
async def payment_exception_handler(request: Request, exc: PaymentError):
    return JSONResponse(
        status_code=400,
        content={"message": str(exc), "type": "payment_error"}
    )

@app.exception_handler(StripeError)
async def stripe_exception_handler(request: Request, exc: StripeError):
    return JSONResponse(
        status_code=400,
        content={"message": str(exc), "type": "stripe_error"}
    )

@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    create_tables()

@app.get("/")
async def root():
    return {
        "message": "Payment Processing API",
        "version": "1.0.0",
        "status": "running",
        "stripe_integration": "enabled"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )