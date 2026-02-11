import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [dashboardData, setDashboardData] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [ingestionForm, setIngestionForm] = useState({
    source_type: 'kafka',
    data_format: 'json',
    source_config: {},
    quality_checks: []
  });

  // Fetch dashboard data
  useEffect(() => {
    const fetchData = async () => {
      try {
        const [dashResponse, jobsResponse, modelsResponse] = await Promise.all([
          fetch('http://localhost:8000/analytics/dashboard'),
          fetch('http://localhost:8000/jobs'),
          fetch('http://localhost:8000/ml/models')
        ]);

        const dashData = await dashResponse.json();
        const jobsData = await jobsResponse.json();
        const modelsData = await modelsResponse.json();

        setDashboardData(dashData);
        setJobs(jobsData.jobs || []);
        setModels(modelsData.models || []);
        setLoading(false);
      } catch (err) {
        setError(err.message);
        setLoading(false);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const handleIngestionSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch('http://localhost:8000/ingest/data', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(ingestionForm),
      });
      
      const result = await response.json();
      alert(`Data ingestion started: ${result.job_id}`);
    } catch (err) {
      alert(`Error: ${err.message}`);
    }
  };

  if (loading) return <div className="loading">Loading AI/ML Platform...</div>;
  if (error) return <div className="error">Error: {error}</div>;

  return (
    <div className="App">
      <header className="app-header">
        <h1>🤖 AI/ML Data Ingestion Platform</h1>
        <nav className="nav-tabs">
          <button 
            className={activeTab === 'dashboard' ? 'active' : ''}
            onClick={() => setActiveTab('dashboard')}
          >
            📊 Dashboard
          </button>
          <button 
            className={activeTab === 'ingestion' ? 'active' : ''}
            onClick={() => setActiveTab('ingestion')}
          >
            📥 Data Ingestion
          </button>
          <button 
            className={activeTab === 'jobs' ? 'active' : ''}
            onClick={() => setActiveTab('jobs')}
          >
            ⚙️ Jobs
          </button>
          <button 
            className={activeTab === 'models' ? 'active' : ''}
            onClick={() => setActiveTab('models')}
          >
            🧠 ML Models
          </button>
        </nav>
      </header>

      <main className="main-content">
        {activeTab === 'dashboard' && dashboardData && (
          <div className="dashboard">
            <div className="metrics-grid">
              <div className="metric-card">
                <h3>Events/Second</h3>
                <div className="metric-value">{dashboardData.real_time_metrics.events_per_second.toLocaleString()}</div>
              </div>
              <div className="metric-card">
                <h3>Processing Latency</h3>
                <div className="metric-value">{dashboardData.real_time_metrics.processing_latency_ms}ms</div>
              </div>
              <div className="metric-card">
                <h3>Data Quality Score</h3>
                <div className="metric-value">{(dashboardData.real_time_metrics.data_quality_score * 100).toFixed(1)}%</div>
              </div>
              <div className="metric-card">
                <h3>Active Pipelines</h3>
                <div className="metric-value">{dashboardData.real_time_metrics.active_pipelines}</div>
              </div>
            </div>

            <div className="charts-section">
              <div className="chart-card">
                <h3>Hourly Statistics</h3>
                <div className="stats-grid">
                  <div>Total Events: {dashboardData.hourly_stats.total_events.toLocaleString()}</div>
                  <div>Failed Events: {dashboardData.hourly_stats.failed_events}</div>
                  <div>Avg Processing Time: {dashboardData.hourly_stats.avg_processing_time}ms</div>
                </div>
              </div>

              <div className="chart-card">
                <h3>Data Sources</h3>
                <div className="sources-list">
                  {dashboardData.data_sources.map((source, index) => (
                    <div key={index} className="source-item">
                      <span className={`status ${source.status}`}></span>
                      <span className="source-name">{source.name}</span>
                      <span className="source-events">{source.events.toLocaleString()} events</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'ingestion' && (
          <div className="ingestion-form">
            <h2>Start Data Ingestion</h2>
            <form onSubmit={handleIngestionSubmit}>
              <div className="form-group">
                <label>Source Type:</label>
                <select 
                  value={ingestionForm.source_type}
                  onChange={(e) => setIngestionForm({...ingestionForm, source_type: e.target.value})}
                >
                  <option value="kafka">Kafka Stream</option>
                  <option value="s3">S3 Batch</option>
                  <option value="api">API Real-time</option>
                  <option value="database">Database</option>
                </select>
              </div>

              <div className="form-group">
                <label>Data Format:</label>
                <select 
                  value={ingestionForm.data_format}
                  onChange={(e) => setIngestionForm({...ingestionForm, data_format: e.target.value})}
                >
                  <option value="json">JSON</option>
                  <option value="csv">CSV</option>
                  <option value="parquet">Parquet</option>
                  <option value="avro">Avro</option>
                </select>
              </div>

              <div className="form-group">
                <label>Quality Checks:</label>
                <div className="checkbox-group">
                  {['schema_validation', 'completeness', 'uniqueness', 'anomaly_detection'].map(check => (
                    <label key={check} className="checkbox-label">
                      <input
                        type="checkbox"
                        checked={ingestionForm.quality_checks.includes(check)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setIngestionForm({
                              ...ingestionForm,
                              quality_checks: [...ingestionForm.quality_checks, check]
                            });
                          } else {
                            setIngestionForm({
                              ...ingestionForm,
                              quality_checks: ingestionForm.quality_checks.filter(c => c !== check)
                            });
                          }
                        }}
                      />
                      {check.replace('_', ' ').toUpperCase()}
                    </label>
                  ))}
                </div>
              </div>

              <button type="submit" className="submit-btn">Start Ingestion</button>
            </form>
          </div>
        )}

        {activeTab === 'jobs' && (
          <div className="jobs-list">
            <h2>Processing Jobs</h2>
            <div className="jobs-grid">
              {jobs.map((job, index) => (
                <div key={index} className="job-card">
                  <div className="job-header">
                    <span className="job-id">{job.job_id}</span>
                    <span className={`job-status ${job.status}`}>{job.status}</span>
                  </div>
                  <div className="job-details">
                    <div>Source: {job.source_type}</div>
                    <div>Records: {job.records_processed.toLocaleString()}</div>
                    <div>Quality: {(job.quality_score * 100).toFixed(1)}%</div>
                    <div>Time: {job.processing_time.toFixed(2)}s</div>
                  </div>
                  {job.errors.length > 0 && (
                    <div className="job-errors">
                      {job.errors.map((error, i) => (
                        <div key={i} className="error-message">{error}</div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'models' && (
          <div className="models-list">
            <h2>ML Models</h2>
            <div className="models-grid">
              {models.map((model, index) => (
                <div key={index} className="model-card">
                  <div className="model-header">
                    <h3>{model.name}</h3>
                    <span className={`model-status ${model.status}`}>{model.status}</span>
                  </div>
                  <div className="model-details">
                    <div>Version: {model.version}</div>
                    {model.accuracy && <div>Accuracy: {(model.accuracy * 100).toFixed(1)}%</div>}
                    {model.f1_score && <div>F1 Score: {(model.f1_score * 100).toFixed(1)}%</div>}
                  </div>
                  <div className="model-actions">
                    <button className="btn-deploy">Deploy</button>
                    <button className="btn-retrain">Retrain</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;