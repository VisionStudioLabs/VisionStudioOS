#!/usr/bin/env python3
from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'order-processing',
        'port': 8005,
        'timestamp': time.time()
    })

@app.route('/ready')
def ready():
    return jsonify({
        'status': 'ready',
        'service': 'order-processing',
        'database': 'connected'
    })

@app.route('/api/status')
def status():
    return jsonify({
        'service': 'order-processing',
        'version': '1.0.0',
        'status': 'running'
    })

if __name__ == '__main__':
    print(f"Starting {'order-processing'} on port 8005")
    app.run(host='0.0.0.0', port=8005, debug=False)
