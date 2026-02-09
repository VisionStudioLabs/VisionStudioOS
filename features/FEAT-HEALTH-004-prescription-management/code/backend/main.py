from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="FEAT-HEALTH-004-prescription-management")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class HealthResponse(BaseModel):
    status: str

@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy")

@app.get("/api/data")
async def get_data():
    return {"message": "Data endpoint", "feature": "FEAT-HEALTH-004-prescription-management"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
