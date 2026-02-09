#!/usr/bin/env python3
"""
Enterprise SaaS Platform Local Demo Server
Vision OS Phase 6.0 - Generated Project Viewer
"""

import http.server
import socketserver
import webbrowser
import os
import json
from pathlib import Path

def start_demo_server():
    """Start local demo server for Enterprise SaaS Platform"""
    
    # Change to feature directory
    feature_dir = Path(__file__).parent
    os.chdir(feature_dir)
    
    # Server configuration
    PORT = 8080
    Handler = http.server.SimpleHTTPRequestHandler
    
    print("🚀 Starting Enterprise SaaS Platform Demo Server...")
    print(f"📁 Serving from: {feature_dir}")
    print(f"🌐 Server URL: http://localhost:{PORT}")
    print("=" * 60)
    
    # Load project info
    try:
        with open('feature.prd.report.json', 'r') as f:
            prd_report = json.load(f)
            print(f"✅ PRD Health: {prd_report['health']['score']}/100 ({prd_report['health']['level'].upper()})")
    except:
        print("⚠️  PRD report not found")
    
    # List generated artifacts
    artifacts = list(feature_dir.glob('*.md')) + list(feature_dir.glob('*.json'))
    print(f"📄 Generated Artifacts: {len(artifacts)}")
    for artifact in sorted(artifacts):
        print(f"   • {artifact.name}")
    
    print("=" * 60)
    print("🎯 Demo Features:")
    print("   • Multi-Platform Architecture (Web/Mobile/Desktop/API)")
    print("   • 15 Enterprise Features")
    print("   • Design System & Tokens")
    print("   • Development Scaffold")
    print("   • Comprehensive Testing")
    print("=" * 60)
    
    # Start server
    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            print(f"🌟 Demo server running at http://localhost:{PORT}")
            print("📱 Opening demo in browser...")
            
            # Open browser
            webbrowser.open(f'http://localhost:{PORT}/demo.html')
            
            print("\n🔧 Available URLs:")
            print(f"   • Demo Dashboard: http://localhost:{PORT}/demo.html")
            print(f"   • Feature Spec: http://localhost:{PORT}/feature.spec.md")
            print(f"   • Design Tokens: http://localhost:{PORT}/design.tokens.md")
            print(f"   • Dev Scaffold: http://localhost:{PORT}/dev.scaffold.md")
            print(f"   • Test Plan: http://localhost:{PORT}/test.plan.md")
            
            print("\n⌨️  Press Ctrl+C to stop server")
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"❌ Port {PORT} is already in use")
            print("💡 Try a different port or stop the existing server")
        else:
            print(f"❌ Server error: {e}")

if __name__ == "__main__":
    start_demo_server()