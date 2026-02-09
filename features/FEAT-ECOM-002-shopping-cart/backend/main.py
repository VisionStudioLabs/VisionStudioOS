"""
Shopping Cart FastAPI Application
Phase 5.0.2: Shopping Cart & Session Management
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from .routes import router as cart_router, session_router
from .database import create_tables
from .exceptions import CartError, SessionExpiredError, InvalidSessionError

# Create FastAPI app
app = FastAPI(
    title="Shopping Cart API",
    description="E-commerce Shopping Cart & Session Management System",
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
app.include_router(cart_router)
app.include_router(session_router)

# Exception handlers
@app.exception_handler(CartError)
async def cart_exception_handler(request: Request, exc: CartError):
    return JSONResponse(
        status_code=400,
        content={"message": str(exc), "type": "cart_error"}
    )

@app.exception_handler(SessionExpiredError)
async def session_expired_handler(request: Request, exc: SessionExpiredError):
    return JSONResponse(
        status_code=401,
        content={"message": "Session expired", "type": "session_expired"}
    )

@app.exception_handler(InvalidSessionError)
async def invalid_session_handler(request: Request, exc: InvalidSessionError):
    return JSONResponse(
        status_code=401,
        content={"message": "Invalid session", "type": "invalid_session"}
    )

@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    create_tables()

@app.get("/")
async def root():
    return {
        "message": "Shopping Cart API",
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
        port=8000,
        reload=True
    )