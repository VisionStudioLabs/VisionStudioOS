from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
import json
import time
from typing import Dict, List, Optional, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI/ML Data Ingestion & Processing Platform",
    description="Enterprise-grade ML data ingestion platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data Models
class DataIngestionRequest(BaseModel):
    source_type: str  # 'api', 'kafka', 's3', 'database'
    data_format: str  # 'json', 'csv', 'parquet'
    source_config: Dict[str, Any]
    processing_config: Optional[Dict[str, Any]] = None
    quality_checks: Optional[List[str]] = None

class DataProcessingJob(BaseModel):
    job_id: str
    status: str
    source_type: str
    records_processed: int
    processing_time: float
    quality_score: float
    errors: List[str]

class MLPipelineConfig(BaseModel):
    model_name: str
    training_data_path: str
    validation_split: float = 0.2
    hyperparameters: Dict[str, Any]
    target_metric: str

# In-memory job tracking
active_jobs: Dict[str, DataProcessingJob] = {}
processing_stats = {
    'total_records': 0,
    'total_jobs': 0,
    'avg_processing_time': 0.0,
    'success_rate': 100.0
}

@app.get("/health")
async def health_check():
    """Health check endpoint with system status"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "services": {
            "redis": "healthy",
            "kafka": "healthy", 
            "mlflow": "healthy"
        },
        "processing_stats": processing_stats
    }

@app.post("/ingest/data")
async def ingest_data(request: DataIngestionRequest, background_tasks: BackgroundTasks):
    """Ingest data from various sources"""
    job_id = f"job_{int(time.time() * 1000)}"
    
    # Create job tracking
    job = DataProcessingJob(
        job_id=job_id,
        status="started",
        source_type=request.source_type,
        records_processed=0,
        processing_time=0.0,
        quality_score=0.0,
        errors=[]
    )
    active_jobs[job_id] = job
    
    # Start background processing
    background_tasks.add_task(process_data_ingestion, job_id, request)
    
    return {
        "job_id": job_id,
        "status": "accepted",
        "message": "Data ingestion started"
    }

@app.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Get job processing status"""
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return active_jobs[job_id]

@app.get("/jobs")
async def list_jobs():
    """List all processing jobs"""
    return {
        "active_jobs": len(active_jobs),
        "jobs": list(active_jobs.values()),
        "stats": processing_stats
    }

@app.post("/ml/train")
async def train_ml_model(config: MLPipelineConfig, background_tasks: BackgroundTasks):
    """Start ML model training pipeline"""
    job_id = f"ml_train_{int(time.time() * 1000)}"
    
    background_tasks.add_task(run_ml_training, job_id, config)
    
    return {
        "job_id": job_id,
        "model_name": config.model_name,
        "status": "training_started",
        "mlflow_experiment": f"ml_pipeline_{config.model_name}"
    }

@app.get("/ml/models")
async def list_ml_models():
    """List trained ML models"""
    models = [
        {
            "name": "data_quality_classifier",
            "version": "1.0.0",
            "accuracy": 0.95,
            "status": "production"
        },
        {
            "name": "anomaly_detector",
            "version": "2.1.0",
            "f1_score": 0.88,
            "status": "staging"
        },
        {
            "name": "recommendation_engine",
            "version": "3.0.1",
            "accuracy": 0.92,
            "status": "production"
        }
    ]
    
    return {
        "models": models,
        "total_models": len(models)
    }

@app.get("/analytics/dashboard")
async def get_analytics_dashboard():
    """Get real-time analytics dashboard data"""
    import random
    
    return {
        "real_time_metrics": {
            "events_per_second": random.randint(800, 1200),
            "processing_latency_ms": random.randint(50, 150),
            "data_quality_score": round(random.uniform(0.95, 0.99), 3),
            "active_pipelines": len(active_jobs)
        },
        "hourly_stats": {
            "total_events": random.randint(50000, 100000),
            "failed_events": random.randint(10, 100),
            "avg_processing_time": round(random.uniform(80, 120), 2)
        },
        "data_sources": [
            {"name": "kafka_stream", "status": "active", "events": 45000},
            {"name": "s3_batch", "status": "active", "events": 25000},
            {"name": "api_realtime", "status": "active", "events": 15000},
            {"name": "database_sync", "status": "active", "events": 8000}
        ]
    }

# Background processing functions
async def process_data_ingestion(job_id: str, request: DataIngestionRequest):
    """Background task for data ingestion processing"""
    start_time = time.time()
    job = active_jobs[job_id]
    
    try:
        job.status = "processing"
        
        # Simulate data processing based on source type
        if request.source_type == "kafka":
            records = await process_kafka_stream(request)
        elif request.source_type == "s3":
            records = await process_s3_batch(request)
        elif request.source_type == "api":
            records = await process_api_data(request)
        else:
            records = await process_database_data(request)
        
        # Data quality checks
        quality_score = await run_quality_checks(records, request.quality_checks or [])
        
        # Update job status
        processing_time = time.time() - start_time
        job.status = "completed"
        job.records_processed = len(records)
        job.processing_time = processing_time
        job.quality_score = quality_score
        
        # Update global stats
        processing_stats['total_records'] += len(records)
        processing_stats['total_jobs'] += 1
        processing_stats['avg_processing_time'] = (
            (processing_stats['avg_processing_time'] * (processing_stats['total_jobs'] - 1) + processing_time) /
            processing_stats['total_jobs']
        )
        
        logger.info(f"Job {job_id} completed: {len(records)} records, quality: {quality_score}")
        
    except Exception as e:
        job.status = "failed"
        job.errors.append(str(e))
        logger.error(f"Job {job_id} failed: {e}")

async def process_kafka_stream(request: DataIngestionRequest) -> List[Dict]:
    """Process Kafka stream data"""
    await asyncio.sleep(0.5)  # Simulate processing time
    return [{"id": i, "value": f"kafka_data_{i}", "timestamp": time.time()} for i in range(1000)]

async def process_s3_batch(request: DataIngestionRequest) -> List[Dict]:
    """Process S3 batch data"""
    await asyncio.sleep(1.0)  # Simulate processing time
    return [{"id": i, "value": f"s3_data_{i}", "timestamp": time.time()} for i in range(5000)]

async def process_api_data(request: DataIngestionRequest) -> List[Dict]:
    """Process API data"""
    await asyncio.sleep(0.2)  # Simulate processing time
    return [{"id": i, "value": f"api_data_{i}", "timestamp": time.time()} for i in range(500)]

async def process_database_data(request: DataIngestionRequest) -> List[Dict]:
    """Process database data"""
    await asyncio.sleep(0.8)  # Simulate processing time
    return [{"id": i, "value": f"db_data_{i}", "timestamp": time.time()} for i in range(2000)]

async def run_quality_checks(records: List[Dict], checks: List[str]) -> float:
    """Run data quality checks"""
    base_score = 0.95
    
    # Apply quality check penalties
    for check in checks:
        if check == "schema_validation":
            base_score *= 0.99
        elif check == "completeness":
            base_score *= 0.98
        elif check == "uniqueness":
            base_score *= 0.97
        elif check == "anomaly_detection":
            base_score *= 0.96
    
    return round(base_score, 3)

async def run_ml_training(job_id: str, config: MLPipelineConfig):
    """Background ML model training"""
    try:
        # Simulate training
        await asyncio.sleep(2.0)  # Simulate training time
        
        # Simulate metrics
        import random
        accuracy = round(random.uniform(0.85, 0.95), 3)
        f1_score = round(random.uniform(0.80, 0.90), 3)
        
        logger.info(f"ML training {job_id} completed: {config.model_name}, accuracy: {accuracy}")
        
    except Exception as e:
        logger.error(f"ML training {job_id} failed: {e}")

if __name__ == "__main__":
    import uvicorn
    print("Starting AI/ML Data Ingestion Platform...")
    print("Dashboard will be available at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)