"""
CP-ABE Privacy Client SDK
"""

import requests
import json

class CPABEClient:
    """Client for CP-ABE Privacy Server"""
    
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url.rstrip('/')
        
    def health(self):
        """Check server health"""
        response = requests.get(f'{self.base_url}/health')
        return response.json()
    
    def keygen(self, user_id: str, attributes: list):
        """Generate user key"""
        response = requests.post(
            f'{self.base_url}/keygen',
            json={'user_id': user_id, 'attributes': attributes}
        )
        return response.json()
    
    def encrypt(self, policy: str, plaintext: str):
        """Encrypt data with policy"""
        response = requests.post(
            f'{self.base_url}/encrypt',
            json={'policy': policy, 'plaintext': plaintext}
        )
        return response.json()
    
    def decrypt(self, user_id: str, ciphertext: dict):
        """Decrypt data"""
        response = requests.post(
            f'{self.base_url}/decrypt',
            json={'user_id': user_id, 'ciphertext': ciphertext}
        )
        return response.json()
    
    def list_users(self):
        """List all users"""
        response = requests.get(f'{self.base_url}/users')
        return response.json()


# Example usage
if __name__ == '__main__':
    client = CPABEClient()
    
    print("=== CP-ABE Client Test ===\n")
    
    # Health check
    print("1. Health check:")
    print(client.health())
    print()
    
    # Register users
    print("2. Register users:")
    alice = client.keygen('alice', ['dept=eng', 'level=senior'])
    print(f"Alice: {alice}")
    
    bob = client.keygen('bob', ['dept=sales', 'level=junior'])
    print(f"Bob: {bob}")
    
    admin = client.keygen('admin', ['role=admin'])
    print(f"Admin: {admin}")
    print()
    
    # Encrypt data
    print("3. Encrypt data:")
    policy = "(dept=eng AND level=senior) OR role=admin"
    result = client.encrypt(policy, "Confidential engineering data")
    ciphertext = result['ciphertext']
    print(f"Policy: {policy}")
    print(f"Encrypted: {ciphertext['policy']}")
    print()
    
    # Decrypt tests
    print("4. Decrypt tests:")
    
    for user in ['alice', 'bob', 'admin']:
        result = client.decrypt(user, ciphertext)
        if result.get('status') == 'success':
            print(f"✅ {user.capitalize()}: {result['plaintext']}")
        else:
            print(f"❌ {user.capitalize()}: {result.get('error', 'Failed')}")
    print()
    
    # List users
    print("5. List users:")
    users = client.list_users()
    for user in users['users']:
        print(f"  - {user['user_id']}: {user['attributes']}")
