"""
Order Management FastAPI Application
Phase 5.0.4: Order Management & Fulfillment
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from .routes import router as order_router
from .database import create_tables
from .exceptions import OrderError, OrderNotFoundError, InvalidOrderStatusError

# Create FastAPI app
app = FastAPI(
    title="Order Management API",
    description="E-commerce Order Management & Fulfillment System",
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
app.include_router(order_router)

# Exception handlers
@app.exception_handler(OrderError)
async def order_exception_handler(request: Request, exc: OrderError):
    return JSONResponse(
        status_code=400,
        content={"message": str(exc), "type": "order_error"}
    )

@app.exception_handler(OrderNotFoundError)
async def order_not_found_handler(request: Request, exc: OrderNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"message": str(exc), "type": "order_not_found"}
    )

@app.exception_handler(InvalidOrderStatusError)
async def invalid_status_handler(request: Request, exc: InvalidOrderStatusError):
    return JSONResponse(
        status_code=400,
        content={"message": str(exc), "type": "invalid_status"}
    )

@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    create_tables()

@app.get("/")
async def root():
    return {
        "message": "Order Management API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=True
    )