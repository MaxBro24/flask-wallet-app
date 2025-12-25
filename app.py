# app.py
from flask import Flask, request, jsonify
from datetime import datetime
import os

app = Flask(__name__)

# Простое хранилище в памяти для демо
wallets = {
    "demo": {"balance": 1000, "currency": "USD"}
}

@app.route('/')
def home():
    return jsonify({
        "service": "Wallet API",
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "GET /wallet": "Get wallet info",
            "POST /wallet/create": "Create new wallet",
            "GET /wallet/<id>/balance": "Get balance",
            "POST /wallet/<id>/transfer": "Make transfer"
        }
    })

@app.route('/wallet', methods=['GET'])
def wallet_info():
    return jsonify({
        "message": "Wallet API is running",
        "version": "1.0",
        "total_wallets": len(wallets)
    })

@app.route('/wallet/create', methods=['POST'])
def create_wallet():
    data = request.json
    wallet_id = data.get('id', f"wallet_{len(wallets) + 1}")
    
    if wallet_id in wallets:
        return jsonify({"error": "Wallet already exists"}), 400
    
    wallets[wallet_id] = {
        "balance": data.get('balance', 0),
        "currency": data.get('currency', 'USD'),
        "created_at": datetime.now().isoformat()
    }
    
    return jsonify({
        "success": True,
        "wallet_id": wallet_id,
        "balance": wallets[wallet_id]['balance'],
        "message": "Wallet created successfully"
    })

@app.route('/wallet/<wallet_id>/balance', methods=['GET'])
def get_balance(wallet_id):
    if wallet_id not in wallets:
        return jsonify({"error": "Wallet not found"}), 404
    
    return jsonify({
        "wallet_id": wallet_id,
        "balance": wallets[wallet_id]['balance'],
        "currency": wallets[wallet_id].get('currency', 'USD')
    })

@app.route('/wallet/<wallet_id>/transfer', methods=['POST'])
def transfer(wallet_id):
    if wallet_id not in wallets:
        return jsonify({"error": "Source wallet not found"}), 404
    
    data = request.json
    amount = data.get('amount')
    to_wallet = data.get('to')
    
    if not amount or not to_wallet:
        return jsonify({"error": "Missing amount or 'to' wallet"}), 400
    
    if amount <= 0:
        return jsonify({"error": "Amount must be positive"}), 400
    
    if wallets[wallet_id]['balance'] < amount:
        return jsonify({"error": "Insufficient funds"}), 400
    
    # Создаем целевой кошелек если не существует
    if to_wallet not in wallets:
        wallets[to_wallet] = {
            "balance": 0,
            "currency": wallets[wallet_id].get('currency', 'USD'),
            "created_at": datetime.now().isoformat()
        }
    
    # Выполняем перевод
    wallets[wallet_id]['balance'] -= amount
    wallets[to_wallet]['balance'] += amount
    
    return jsonify({
        "success": True,
        "from": wallet_id,
        "to": to_wallet,
        "amount": amount,
        "new_balance": wallets[wallet_id]['balance']
    })

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Wallet API",
        "environment": os.getenv('ENVIRONMENT', 'development')
    })

# Важно: Cyclic ожидает переменную 'app' для запуска
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=port, debug=False)