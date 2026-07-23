#!/usr/bin/env python3
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/predict')
def predict():
    smiles = request.args.get('smiles', '')
    return jsonify({
        "smiles": smiles,
        "toxicity": "low",
        "confidence": 0.87
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
