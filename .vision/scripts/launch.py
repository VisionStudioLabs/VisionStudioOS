#!/usr/bin/env python3
"""
Vision OS Production Launcher - Unified Version
Consolidates all launcher functionality into one reliable script
"""

import sys
import subprocess
import time
import webbrowser
import socket
from pathlib import Path

def find_free_port(start_port=8000):
    """Find available port"""
    for port in range(start_port, start_port + 100):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    return None

def launch_production():
    """Launch complete production environment"""
    feature_dir = Path("features/FEAT-AIML-001-data-ingestion").resolve()
    backend_dir = feature_dir / "code" / "backend"
    frontend_dir = feature_dir / "code" / "frontend"
    
    # Find available ports
    backend_port = find_free_port(8080)
    frontend_port = find_free_port(3000)
    
    if not backend_port or not frontend_port:
        print("ERROR: Could not find available ports")
        return False
    
    print("=" * 50)
    print("VISION OS PRODUCTION LAUNCHER")
    print("=" * 50)
    print(f"Backend: localhost:{backend_port}")
    print(f"Frontend: localhost:{frontend_port}")
    print()
    
    # Start backend
    print("Starting backend...")
    backend_process = subprocess.Popen([
        sys.executable, "-m", "uvicorn", "main_simple:app", 
        "--host", "0.0.0.0", "--port", str(backend_port)
    ], cwd=str(backend_dir))
    
    time.sleep(3)
    
    # Create frontend
    public_dir = frontend_dir / "public"
    public_dir.mkdir(exist_ok=True)
    
    html_content = f'''<!DOCTYPE html>
<html>
<head>
    <title>AI/ML Platform - Production</title>
    <style>
        body {{ font-family: Arial; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }}
        .status {{ background: #28a745; color: white; padding: 5px 15px; border-radius: 20px; display: inline-block; }}
        .btn {{ background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; margin: 5px; cursor: pointer; }}
        .result {{ margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 5px; max-height: 300px; overflow-y: auto; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>AI/ML Data Ingestion Platform</h1>
        <span class="status">PRODUCTION LIVE</span>
        <p>Backend: localhost:{backend_port} | Frontend: localhost:{frontend_port}</p>
        
        <h3>Live API Testing</h3>
        <button class="btn" onclick="testHealth()">Health Check</button>
        <button class="btn" onclick="loadModels()">ML Models</button>
        <button class="btn" onclick="startIngestion()">Start Ingestion</button>
        <button class="btn" onclick="window.open('http://localhost:{backend_port}/docs')">API Docs</button>
        
        <div id="result" class="result">Ready to test API...</div>
    </div>
    
    <script>
        const API_BASE = 'http://localhost:{backend_port}';
        
        async function testHealth() {{
            document.getElementById('result').innerHTML = 'Testing...';
            try {{
                const response = await fetch(`${{API_BASE}}/health`);
                const data = await response.json();
                document.getElementById('result').innerHTML = '<h4>SUCCESS</h4><pre>' + JSON.stringify(data, null, 2) + '</pre>';
            }} catch (error) {{
                document.getElementById('result').innerHTML = '<h4>ERROR: ' + error.message + '</h4>';
            }}
        }}
        
        async function loadModels() {{
            try {{
                const response = await fetch(`${{API_BASE}}/ml/models`);
                const data = await response.json();
                document.getElementById('result').innerHTML = '<h4>ML Models</h4><pre>' + JSON.stringify(data, null, 2) + '</pre>';
            }} catch (error) {{
                document.getElementById('result').innerHTML = '<h4>ERROR: ' + error.message + '</h4>';
            }}
        }}
        
        async function startIngestion() {{
            try {{
                const response = await fetch(`${{API_BASE}}/ingest/data`, {{
                    method: 'POST',
                    headers: {{'Content-Type': 'application/json'}},
                    body: JSON.stringify({{
                        source_type: 'kafka',
                        data_format: 'json',
                        source_config: {{}},
                        quality_checks: ['schema_validation']
                    }})
                }});
                const data = await response.json();
                document.getElementById('result').innerHTML = '<h4>Ingestion Started</h4><pre>' + JSON.stringify(data, null, 2) + '</pre>';
            }} catch (error) {{
                document.getElementById('result').innerHTML = '<h4>ERROR: ' + error.message + '</h4>';
            }}
        }}
        
        setTimeout(testHealth, 2000);
    </script>
</body>
</html>'''
    
    (public_dir / "index.html").write_text(html_content, encoding='utf-8')
    
    # Start frontend
    print("Starting frontend...")
    frontend_process = subprocess.Popen([
        sys.executable, "-m", "http.server", str(frontend_port)
    ], cwd=str(public_dir))
    
    time.sleep(2)
    
    # Open browsers
    webbrowser.open(f"http://localhost:{frontend_port}")
    webbrowser.open(f"http://localhost:{backend_port}/docs")
    
    print("=" * 50)
    print("PRODUCTION ENVIRONMENT RUNNING!")
    print(f"Frontend: http://localhost:{frontend_port}")
    print(f"Backend: http://localhost:{backend_port}")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")
        backend_process.terminate()
        frontend_process.terminate()
        print("Stopped!")
    
    return True

if __name__ == "__main__":
    launch_production()