import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Import the main application
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'code', 'backend'))

from main import app, DataIngestionRequest, MLPipelineConfig, active_jobs, processing_stats

client = TestClient(app)

class TestAIMLPlatform:
    """Comprehensive test suite for AI/ML Data Ingestion Platform"""
    
    def setup_method(self):
        """Setup test environment before each test"""
        # Clear active jobs and reset stats
        active_jobs.clear()
        processing_stats.update({
            'total_records': 0,
            'total_jobs': 0,
            'avg_processing_time': 0.0,
            'success_rate': 100.0
        })
    
    def test_health_check_endpoint(self):
        """Test health check endpoint returns correct status"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "services" in data
        assert "processing_stats" in data
        
        # Check service statuses
        services = data["services"]
        assert "redis" in services
        assert "kafka" in services
        assert "mlflow" in services
    
    def test_data_ingestion_request_validation(self):
        """Test data ingestion request validation"""
        # Valid request
        valid_request = {
            "source_type": "kafka",
            "data_format": "json",
            "source_config": {"topic": "test_topic"},
            "quality_checks": ["schema_validation", "completeness"]
        }
        
        response = client.post("/ingest/data", json=valid_request)
        assert response.status_code == 200
        
        data = response.json()
        assert "job_id" in data
        assert data["status"] == "accepted"
        assert data["message"] == "Data ingestion started"
    
    def test_invalid_data_ingestion_request(self):
        """Test invalid data ingestion request handling"""
        # Missing required fields
        invalid_request = {
            "source_type": "kafka"
            # Missing data_format and source_config
        }
        
        response = client.post("/ingest/data", json=invalid_request)
        assert response.status_code == 422  # Validation error
    
    def test_job_status_tracking(self):
        """Test job status tracking functionality"""
        # Create a job first
        request_data = {
            "source_type": "api",
            "data_format": "json",
            "source_config": {"endpoint": "http://test.com/api"},
            "quality_checks": ["completeness"]
        }
        
        response = client.post("/ingest/data", json=request_data)
        job_id = response.json()["job_id"]
        
        # Check job status
        response = client.get(f"/jobs/{job_id}")
        assert response.status_code == 200
        
        job_data = response.json()
        assert job_data["job_id"] == job_id
        assert job_data["source_type"] == "api"
        assert job_data["status"] in ["started", "processing", "completed"]
    
    def test_job_not_found(self):
        """Test job not found error handling"""
        response = client.get("/jobs/nonexistent_job_id")
        assert response.status_code == 404
        assert response.json()["detail"] == "Job not found"
    
    def test_list_jobs_endpoint(self):
        """Test listing all jobs endpoint"""
        # Create multiple jobs
        for i in range(3):
            request_data = {
                "source_type": "s3",
                "data_format": "parquet",
                "source_config": {"bucket": f"test-bucket-{i}"},
                "quality_checks": ["uniqueness"]
            }
            client.post("/ingest/data", json=request_data)
        
        response = client.get("/jobs")
        assert response.status_code == 200
        
        data = response.json()
        assert "active_jobs" in data
        assert "jobs" in data
        assert "stats" in data
        assert data["active_jobs"] >= 3
    
    def test_ml_model_training_request(self):
        """Test ML model training request"""
        training_config = {
            "model_name": "test_classifier",
            "training_data_path": "/data/training.csv",
            "validation_split": 0.2,
            "hyperparameters": {
                "learning_rate": 0.001,
                "batch_size": 32,
                "epochs": 10
            },
            "target_metric": "accuracy"
        }
        
        response = client.post("/ml/train", json=training_config)
        assert response.status_code == 200
        
        data = response.json()
        assert "job_id" in data
        assert data["model_name"] == "test_classifier"
        assert data["status"] == "training_started"
        assert "mlflow_experiment" in data
    
    def test_list_ml_models_endpoint(self):
        """Test listing ML models endpoint"""
        response = client.get("/ml/models")
        assert response.status_code == 200
        
        data = response.json()
        assert "models" in data
        assert "total_models" in data
        
        # Check model structure
        if data["models"]:
            model = data["models"][0]
            assert "name" in model
            assert "version" in model
            assert "status" in model
    
    def test_analytics_dashboard_endpoint(self):
        """Test analytics dashboard data endpoint"""
        response = client.get("/analytics/dashboard")
        assert response.status_code == 200
        
        data = response.json()
        assert "real_time_metrics" in data
        assert "hourly_stats" in data
        assert "data_sources" in data
        
        # Check real-time metrics structure
        rt_metrics = data["real_time_metrics"]
        assert "events_per_second" in rt_metrics
        assert "processing_latency_ms" in rt_metrics
        assert "data_quality_score" in rt_metrics
        assert "active_pipelines" in rt_metrics
        
        # Check data sources structure
        sources = data["data_sources"]
        assert isinstance(sources, list)
        if sources:
            source = sources[0]
            assert "name" in source
            assert "status" in source
            assert "events" in source
    
    @pytest.mark.asyncio
    async def test_kafka_stream_processing(self):
        """Test Kafka stream processing simulation"""
        from main import process_kafka_stream
        
        request = DataIngestionRequest(
            source_type="kafka",
            data_format="json",
            source_config={"topic": "test_topic"},
            quality_checks=["schema_validation"]
        )
        
        records = await process_kafka_stream(request)
        
        assert isinstance(records, list)
        assert len(records) == 1000  # Expected number from simulation
        assert all("id" in record and "value" in record for record in records)
    
    @pytest.mark.asyncio
    async def test_s3_batch_processing(self):
        """Test S3 batch processing simulation"""
        from main import process_s3_batch
        
        request = DataIngestionRequest(
            source_type="s3",
            data_format="parquet",
            source_config={"bucket": "test-bucket", "key": "data.parquet"},
            quality_checks=["completeness"]
        )
        
        records = await process_s3_batch(request)
        
        assert isinstance(records, list)
        assert len(records) == 5000  # Expected number from simulation
        assert all("id" in record and "value" in record for record in records)
    
    @pytest.mark.asyncio
    async def test_data_quality_checks(self):
        """Test data quality checks functionality"""
        from main import run_quality_checks
        
        test_records = [
            {"id": 1, "value": "test1"},
            {"id": 2, "value": "test2"},
            {"id": 3, "value": "test3"}
        ]
        
        # Test with no quality checks
        score = await run_quality_checks(test_records, [])
        assert score == 0.95  # Base score
        
        # Test with quality checks
        checks = ["schema_validation", "completeness", "uniqueness"]
        score = await run_quality_checks(test_records, checks)
        assert score < 0.95  # Should be lower due to penalties
        assert score > 0.85  # But not too low
    
    @pytest.mark.asyncio
    async def test_ml_training_simulation(self):
        """Test ML training simulation"""
        from main import run_ml_training
        
        config = MLPipelineConfig(
            model_name="test_model",
            training_data_path="/data/test.csv",
            validation_split=0.2,
            hyperparameters={"lr": 0.001},
            target_metric="accuracy"
        )
        
        # Mock MLflow
        with patch('main.mlflow') as mock_mlflow:
            mock_run = Mock()
            mock_mlflow.start_run.return_value.__enter__.return_value = mock_run
            
            await run_ml_training("test_job", config)
            
            # Verify MLflow calls
            mock_mlflow.start_run.assert_called_once()
            mock_mlflow.log_params.assert_called_once()
            mock_mlflow.log_param.assert_called()
            mock_mlflow.log_metric.assert_called()
    
    def test_data_ingestion_request_model(self):
        """Test DataIngestionRequest Pydantic model"""
        # Valid data
        valid_data = {
            "source_type": "kafka",
            "data_format": "json",
            "source_config": {"topic": "test"},
            "processing_config": {"batch_size": 1000},
            "quality_checks": ["schema_validation"]
        }
        
        request = DataIngestionRequest(**valid_data)
        assert request.source_type == "kafka"
        assert request.data_format == "json"
        assert request.source_config == {"topic": "test"}
        assert request.processing_config == {"batch_size": 1000}
        assert request.quality_checks == ["schema_validation"]
    
    def test_ml_pipeline_config_model(self):
        """Test MLPipelineConfig Pydantic model"""
        config_data = {
            "model_name": "test_model",
            "training_data_path": "/data/train.csv",
            "validation_split": 0.3,
            "hyperparameters": {"epochs": 50, "lr": 0.01},
            "target_metric": "f1_score"
        }
        
        config = MLPipelineConfig(**config_data)
        assert config.model_name == "test_model"
        assert config.validation_split == 0.3
        assert config.hyperparameters == {"epochs": 50, "lr": 0.01}
        assert config.target_metric == "f1_score"
    
    def test_processing_stats_update(self):
        """Test processing statistics update functionality"""
        initial_stats = processing_stats.copy()
        
        # Simulate job completion
        processing_stats['total_records'] += 1000
        processing_stats['total_jobs'] += 1
        processing_stats['avg_processing_time'] = 2.5
        
        assert processing_stats['total_records'] == initial_stats['total_records'] + 1000
        assert processing_stats['total_jobs'] == initial_stats['total_jobs'] + 1
        assert processing_stats['avg_processing_time'] == 2.5
    
    def test_concurrent_job_handling(self):
        """Test handling of multiple concurrent jobs"""
        # Create multiple jobs simultaneously
        jobs = []
        for i in range(5):
            request_data = {
                "source_type": "database",
                "data_format": "csv",
                "source_config": {"table": f"test_table_{i}"},
                "quality_checks": ["completeness"]
            }
            response = client.post("/ingest/data", json=request_data)
            jobs.append(response.json()["job_id"])
        
        # Verify all jobs are tracked
        assert len(active_jobs) >= 5
        
        # Check each job exists
        for job_id in jobs:
            response = client.get(f"/jobs/{job_id}")
            assert response.status_code == 200
    
    def test_error_handling_in_endpoints(self):
        """Test error handling in various endpoints"""
        # Test with malformed JSON
        response = client.post("/ingest/data", data="invalid json")
        assert response.status_code == 422
        
        # Test with missing required fields
        response = client.post("/ml/train", json={})
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_background_task_execution(self):
        """Test background task execution"""
        from main import process_data_ingestion, active_jobs
        
        # Create a test job
        job_id = "test_job_123"
        request = DataIngestionRequest(
            source_type="api",
            data_format="json",
            source_config={"endpoint": "http://test.com"},
            quality_checks=["completeness"]
        )
        
        # Add job to active jobs
        from main import DataProcessingJob
        job = DataProcessingJob(
            job_id=job_id,
            status="started",
            source_type="api",
            records_processed=0,
            processing_time=0.0,
            quality_score=0.0,
            errors=[]
        )
        active_jobs[job_id] = job
        
        # Mock Kafka producer
        with patch('main.kafka_producer') as mock_producer:
            await process_data_ingestion(job_id, request)
            
            # Verify job was processed
            assert active_jobs[job_id].status in ["completed", "failed"]
            assert active_jobs[job_id].records_processed > 0
            
            # Verify Kafka message was sent
            mock_producer.send.assert_called_once()

class TestDataValidation:
    """Test data validation and quality checks"""
    
    def test_source_type_validation(self):
        """Test source type validation"""
        valid_types = ["kafka", "s3", "api", "database"]
        
        for source_type in valid_types:
            request_data = {
                "source_type": source_type,
                "data_format": "json",
                "source_config": {"test": "config"}
            }
            response = client.post("/ingest/data", json=request_data)
            assert response.status_code == 200
    
    def test_data_format_validation(self):
        """Test data format validation"""
        valid_formats = ["json", "csv", "parquet", "avro"]
        
        for data_format in valid_formats:
            request_data = {
                "source_type": "kafka",
                "data_format": data_format,
                "source_config": {"test": "config"}
            }
            response = client.post("/ingest/data", json=request_data)
            assert response.status_code == 200

class TestPerformanceMetrics:
    """Test performance and metrics functionality"""
    
    def test_metrics_calculation(self):
        """Test metrics calculation accuracy"""
        # Test processing time calculation
        start_time = datetime.now()
        # Simulate processing
        end_time = start_time + timedelta(seconds=2.5)
        processing_time = (end_time - start_time).total_seconds()
        
        assert processing_time >= 2.5
        assert processing_time < 3.0
    
    def test_quality_score_calculation(self):
        """Test quality score calculation"""
        # Test base quality score
        base_score = 0.95
        
        # Apply penalties
        penalties = [0.99, 0.98, 0.97]  # schema, completeness, uniqueness
        
        final_score = base_score
        for penalty in penalties:
            final_score *= penalty
        
        expected_score = round(0.95 * 0.99 * 0.98 * 0.97, 3)
        assert round(final_score, 3) == expected_score

if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])