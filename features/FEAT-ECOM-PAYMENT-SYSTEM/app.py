#!/usr/bin/env python3
from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'payment-system',
        'port': 8003,
        'timestamp': time.time()
    })

@app.route('/ready')
def ready():
    return jsonify({
        'status': 'ready',
        'service': 'payment-system',
        'database': 'connected'
    })

@app.route('/api/status')
def status():
    return jsonify({
        'service': 'payment-system',
        'version': '1.0.0',
        'status': 'running'
    })

if __name__ == '__main__':
    print(f"Starting {'payment-system'} on port 8003")
    app.run(host='0.0.0.0', port=8003, debug=False)
