#!/usr/bin/env python3
from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'shopping-cart',
        'port': 8002,
        'timestamp': time.time()
    })

@app.route('/ready')
def ready():
    return jsonify({
        'status': 'ready',
        'service': 'shopping-cart',
        'database': 'connected'
    })

@app.route('/api/status')
def status():
    return jsonify({
        'service': 'shopping-cart',
        'version': '1.0.0',
        'status': 'running'
    })

if __name__ == '__main__':
    print(f"Starting {'shopping-cart'} on port 8002")
    app.run(host='0.0.0.0', port=8002, debug=False)
