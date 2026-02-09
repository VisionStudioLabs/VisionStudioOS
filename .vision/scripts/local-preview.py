#!/usr/bin/env python3
"""
Vision OS Local Preview Server
로컬에서 생성된 시스템을 미리 확인
"""

import subprocess
import webbrowser
import time
from pathlib import Path
from threading import Thread

class LocalPreviewServer:
    
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.backend_process = None
        self.frontend_process = None
        
    def start_backend(self):
        """Start backend server"""
        backend_dir = self.feature_dir / "code" / "backend"
        if not backend_dir.exists():
            print("[SKIP] Backend not found")
            return
        
        main_file = backend_dir / "main.py"
        if main_file.exists():
            print("[START] Backend server on http://localhost:8000")
            self.backend_process = subprocess.Popen(
                ["python", "main.py"],
                cwd=backend_dir
            )
    
    def start_frontend(self):
        """Start frontend server"""
        frontend_dir = self.feature_dir / "code" / "frontend"
        if not frontend_dir.exists():
            print("[SKIP] Frontend not found")
            return
        
        # Create simple preview HTML
        preview_html = frontend_dir / "preview.html"
        if not preview_html.exists():
            self._create_preview_html(preview_html)
        
        print("[START] Frontend preview on http://localhost:3000")
        print("[INFO] Opening browser...")
        
        # Open in browser
        time.sleep(2)
        webbrowser.open(f"file://{preview_html.absolute()}")
    
    def _create_preview_html(self, output_file):
        """Create preview HTML file"""
        app_jsx = self.feature_dir / "code" / "frontend" / "App.jsx"
        app_css = self.feature_dir / "code" / "frontend" / "App.css"
        
        jsx_content = app_jsx.read_text() if app_jsx.exists() else ""
        css_content = app_css.read_text() if app_css.exists() else ""
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.feature_dir.name} - Preview</title>
    <script crossorigin src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
    <style>
        {css_content}
        
        body {{
            margin: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
        }}
        
        .preview-header {{
            background: #2c3e50;
            color: white;
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .preview-badge {{
            background: #27ae60;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }}
        
        .preview-info {{
            background: #f8f9fa;
            padding: 10px 30px;
            border-bottom: 1px solid #dee2e6;
            font-size: 14px;
            color: #6c757d;
        }}
    </style>
</head>
<body>
    <div class="preview-header">
        <h2>Vision OS Local Preview</h2>
        <div class="preview-badge">PREVIEW MODE</div>
    </div>
    <div class="preview-info">
        Feature: {self.feature_dir.name} | Backend: http://localhost:8000 | Status: Development
    </div>
    
    <div id="root"></div>
    
    <script type="text/babel">
        {jsx_content}
        
        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<App />);
    </script>
</body>
</html>"""
        
        output_file.write_text(html)
    
    def start(self):
        """Start preview server"""
        print("="*70)
        print("VISION OS LOCAL PREVIEW SERVER")
        print("="*70)
        print(f"Feature: {self.feature_dir.name}")
        print()
        
        # Start backend in thread
        backend_thread = Thread(target=self.start_backend)
        backend_thread.daemon = True
        backend_thread.start()
        
        # Wait a bit for backend to start
        time.sleep(2)
        
        # Start frontend
        self.start_frontend()
        
        print()
        print("="*70)
        print("PREVIEW SERVER RUNNING")
        print("="*70)
        print("Backend API: http://localhost:8000")
        print("Frontend: Browser opened")
        print()
        print("Press Ctrl+C to stop")
        print("="*70)
        
        try:
            # Keep running
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[STOP] Shutting down preview server...")
            if self.backend_process:
                self.backend_process.terminate()

def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python local-preview.py <feature_dir>")
        print("\nExample:")
        print("  python local-preview.py features/FEAT-HEALTH-001-patient-records")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    server = LocalPreviewServer(feature_dir)
    server.start()

if __name__ == "__main__":
    main()
