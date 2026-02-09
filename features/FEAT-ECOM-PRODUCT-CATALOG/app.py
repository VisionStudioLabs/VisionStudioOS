#!/usr/bin/env python3
from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'product-catalog',
        'port': 8001,
        'timestamp': time.time()
    })

@app.route('/ready')
def ready():
    return jsonify({
        'status': 'ready',
        'service': 'product-catalog',
        'database': 'connected'
    })

@app.route('/api/status')
def status():
    return jsonify({
        'service': 'product-catalog',
        'version': '1.0.0',
        'status': 'running'
    })

if __name__ == '__main__':
    print(f"Starting {'product-catalog'} on port 8001")
    app.run(host='0.0.0.0', port=8001, debug=False)
