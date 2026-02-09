#!/usr/bin/env python3
"""
Simple Test Service - No Database Required
For initial integration testing
"""

from fastapi import FastAPI
import uvicorn

app = FastAPI(title="Test Product Catalog", version="1.0.0")

@app.get("/")
async def root():
    return {
        "message": "Test Product Catalog API v1.0",
        "status": "operational",
        "features": ["basic_testing"]
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "product-catalog-test",
        "version": "1.0.0"
    }

@app.get("/api/products")
async def list_products():
    return {
        "products": [
            {"id": 1, "name": "Test Product 1", "price": 29.99},
            {"id": 2, "name": "Test Product 2", "price": 39.99}
        ],
        "total": 2
    }

@app.get("/api/categories")
async def list_categories():
    return {
        "categories": [
            {"id": 1, "name": "Electronics"},
            {"id": 2, "name": "Books"}
        ]
    }

if __name__ == "__main__":
    print("Starting Test Product Catalog Service on port 8001...")
    uvicorn.run(app, host="0.0.0.0", port=8001)