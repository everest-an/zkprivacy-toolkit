# CP-ABE Privacy System

Attribute-Based Encryption system for selective information disclosure in DChat.

## Features

- ✅ Fine-grained access control with attribute-based policies
- ✅ REST API for easy integration
- ✅ Python SDK for client applications
- ✅ Support for complex policies (AND, OR operators)
- ✅ Lightweight and production-ready

## Quick Start

### Install Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install pycryptodome cryptography flask requests
```

### Run Server

```bash
python server.py
```

Server runs on `http://localhost:5000`

### Use Client SDK

```python
from client import CPABEClient

client = CPABEClient('http://localhost:5000')

# Register user with attributes
client.keygen('alice', ['dept=eng', 'level=senior'])

# Encrypt with policy
result = client.encrypt(
    policy="(dept=eng AND level=senior) OR role=admin",
    plaintext="Secret data"
)

# Decrypt
plaintext = client.decrypt('alice', result['ciphertext'])
print(plaintext)  # "Secret data"
```

## API Reference

### POST /keygen

Generate user key for attributes.

**Request:**
```json
{
  "user_id": "alice",
  "attributes": ["dept=eng", "level=senior"]
}
```

**Response:**
```json
{
  "status": "success",
  "user_id": "alice",
  "attributes": ["dept=eng", "level=senior"],
  "key": "base64_encoded_key"
}
```

### POST /encrypt

Encrypt data with access policy.

**Request:**
```json
{
  "policy": "(dept=eng AND level=senior) OR role=admin",
  "plaintext": "Secret data"
}
```

**Response:**
```json
{
  "status": "success",
  "ciphertext": {
    "policy": "...",
    "ciphertext": "...",
    "nonce": "...",
    "tag": "..."
  }
}
```

### POST /decrypt

Decrypt ciphertext with user key.

**Request:**
```json
{
  "user_id": "alice",
  "ciphertext": { ... }
}
```

**Response (Success):**
```json
{
  "status": "success",
  "plaintext": "Secret data"
}
```

**Response (Access Denied):**
```json
{
  "status": "error",
  "error": "Access denied"
}
```

## Integration with DChat

```python
from client import CPABEClient

cpabe = CPABEClient('https://cpabe.dchat.io')

# User profile with selective disclosure
profile = {
    "name": "Alice",
    "email": "alice@example.com",
    "salary": "$150,000",
    "phone": "+1234567890"
}

# Encrypt sensitive fields
salary_ct = cpabe.encrypt(
    policy="role=hr OR role=manager",
    plaintext=profile['salary']
)

phone_ct = cpabe.encrypt(
    policy="connection=verified",
    plaintext=profile['phone']
)

# Only HR/managers can see salary
# Only verified connections can see phone
```

## Policy Syntax

### Simple Attribute
```
dept=engineering
```

### AND Operator
```
dept=engineering AND level=senior
```

### OR Operator
```
role=admin OR role=manager
```

### Combined
```
(dept=engineering AND level=senior) OR role=admin
```

## Testing

```bash
# Run server in one terminal
python server.py

# Run client test in another terminal
python client.py
```

Expected output:
```
✅ Alice: Confidential engineering data
❌ Bob: Access denied
✅ Admin: Confidential engineering data
```

## Production Deployment

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "server.py"]
```

### Environment Variables

```bash
export CPABE_SECRET_KEY="your-secret-key"
export CPABE_PORT=5000
export CPABE_HOST="0.0.0.0"
```

## Security Notes

⚠️ **This is a simplified implementation for demonstration.**

For production use:
1. Use a full CP-ABE library with pairing-based cryptography (e.g., charm-crypto)
2. Store master keys in HSM or secure key management system
3. Use HTTPS for all API communications
4. Implement proper authentication and rate limiting
5. Audit all encryption/decryption operations

## License

MIT License

## Contact

- Email: dev@dchat.io
- GitHub: https://github.com/everest-an/dchat
