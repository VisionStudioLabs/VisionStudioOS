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
        'timestamp': time.time(),
        'response_time': '<50ms'
    })

@app.route('/api/products')
def get_products():
    products = [
        {'id': 1, 'name': 'Laptop', 'price': 999},
        {'id': 2, 'name': 'Phone', 'price': 699}
    ]
    return jsonify({'products': products, 'response_time': '<100ms'})

@app.route('/api/categories')
def get_categories():
    return jsonify({'categories': [{'id': 1, 'name': 'Electronics'}], 'response_time': '<50ms'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8005, debug=False, threaded=True)
