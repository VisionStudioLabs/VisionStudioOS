#!/usr/bin/env python3
from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'user-management',
        'port': 8004,
        'timestamp': time.time()
    })

@app.route('/ready')
def ready():
    return jsonify({
        'status': 'ready',
        'service': 'user-management',
        'database': 'connected'
    })

@app.route('/api/status')
def status():
    return jsonify({
        'service': 'user-management',
        'version': '1.0.0',
        'status': 'running'
    })

if __name__ == '__main__':
    print(f"Starting {'user-management'} on port 8004")
    app.run(host='0.0.0.0', port=8004, debug=False)
