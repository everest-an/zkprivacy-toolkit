"""
CP-ABE Privacy Server
REST API for attribute-based encryption operations
"""

from flask import Flask, request, jsonify
from cpabe_simple import SimpleCPABE
import json

app = Flask(__name__)
cpabe = SimpleCPABE()

# In-memory storage (use database in production)
master_keys = cpabe.setup()
user_keys = {}

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({'status': 'ok', 'service': 'CP-ABE Privacy Server'})

@app.route('/setup', methods=['POST'])
def setup():
    """Initialize system (admin only)"""
    global master_keys
    master_keys = cpabe.setup()
    return jsonify({
        'status': 'success',
        'mpk': master_keys['mpk']
    })

@app.route('/keygen', methods=['POST'])
def keygen():
    """Generate user key for attributes"""
    data = request.json
    user_id = data.get('user_id')
    attributes = data.get('attributes', [])
    
    if not user_id or not attributes:
        return jsonify({'error': 'user_id and attributes required'}), 400
    
    user_key = cpabe.keygen(attributes, master_keys['msk'])
    user_keys[user_id] = user_key
    
    return jsonify({
        'status': 'success',
        'user_id': user_id,
        'attributes': user_key['attributes'],
        'key': user_key['key']
    })

@app.route('/encrypt', methods=['POST'])
def encrypt():
    """Encrypt data with access policy"""
    data = request.json
    policy = data.get('policy')
    plaintext = data.get('plaintext')
    
    if not policy or not plaintext:
        return jsonify({'error': 'policy and plaintext required'}), 400
    
    # Convert plaintext to bytes
    if isinstance(plaintext, str):
        plaintext = plaintext.encode()
    
    encrypted = cpabe.encrypt(policy, plaintext, master_keys['mpk'])
    
    return jsonify({
        'status': 'success',
        'ciphertext': encrypted
    })

@app.route('/decrypt', methods=['POST'])
def decrypt():
    """Decrypt ciphertext with user key"""
    data = request.json
    user_id = data.get('user_id')
    ciphertext = data.get('ciphertext')
    
    if not user_id or not ciphertext:
        return jsonify({'error': 'user_id and ciphertext required'}), 400
    
    if user_id not in user_keys:
        return jsonify({'error': 'User key not found'}), 404
    
    user_key = user_keys[user_id]
    
    try:
        plaintext = cpabe.decrypt(ciphertext, user_key, master_keys['msk'])
        return jsonify({
            'status': 'success',
            'plaintext': plaintext.decode()
        })
    except PermissionError as e:
        return jsonify({
            'status': 'error',
            'error': 'Access denied',
            'message': str(e)
        }), 403

@app.route('/users', methods=['GET'])
def list_users():
    """List all registered users"""
    users = [
        {
            'user_id': uid,
            'attributes': key['attributes']
        }
        for uid, key in user_keys.items()
    ]
    return jsonify({'users': users})

if __name__ == '__main__':
    print("🚀 Starting CP-ABE Privacy Server...")
    print(f"📝 Master Public Key: {master_keys['mpk'][:50]}...")
    print("🌐 Server running on http://0.0.0.0:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
