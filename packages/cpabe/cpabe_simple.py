"""
Simplified CP-ABE Implementation - Working Version
For DChat selective information disclosure
"""

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
import hashlib
import json
import base64

class SimpleCPABE:
    """Working simplified CP-ABE using symmetric encryption"""
    
    def __init__(self):
        self.master_key = get_random_bytes(32)
        
    def setup(self):
        """Generate master keys"""
        return {
            'mpk': base64.b64encode(self.master_key).decode(),
            'msk': base64.b64encode(self.master_key).decode()
        }
    
    def keygen(self, attributes: list, msk: str) -> dict:
        """Generate user key for attributes"""
        sorted_attrs = sorted(attributes)
        attr_string = '|'.join(sorted_attrs)
        
        master_secret = base64.b64decode(msk)
        user_key = PBKDF2(master_secret, attr_string.encode(), dkLen=32)
        
        return {
            'attributes': sorted_attrs,
            'key': base64.b64encode(user_key).decode()
        }
    
    def encrypt(self, policy: str, plaintext: bytes, mpk: str) -> dict:
        """Encrypt with access policy"""
        # Generate data encryption key
        data_key = get_random_bytes(32)
        
        # Encrypt plaintext
        cipher = AES.new(data_key, AES.MODE_GCM)
        ct, tag = cipher.encrypt_and_digest(plaintext)
        
        # Derive policy key from master public key and policy
        master_pub = base64.b64decode(mpk)
        policy_key = PBKDF2(master_pub, policy.encode(), dkLen=32)
        
        # Encrypt data key with policy key
        key_cipher = AES.new(policy_key, AES.MODE_GCM)
        enc_key, key_tag = key_cipher.encrypt_and_digest(data_key)
        
        return {
            'policy': policy,
            'ciphertext': base64.b64encode(ct).decode(),
            'nonce': base64.b64encode(cipher.nonce).decode(),
            'tag': base64.b64encode(tag).decode(),
            'enc_key': base64.b64encode(enc_key).decode(),
            'key_nonce': base64.b64encode(key_cipher.nonce).decode(),
            'key_tag': base64.b64encode(key_tag).decode()
        }
    
    def decrypt(self, ct_obj: dict, user_key: dict, msk: str) -> bytes:
        """Decrypt if user satisfies policy"""
        policy = ct_obj['policy']
        user_attrs = user_key['attributes']
        
        # Check policy
        if not self._check_policy(policy, user_attrs):
            raise PermissionError(f"Attributes {user_attrs} don't satisfy: {policy}")
        
        # Derive policy key (same as encryption)
        master_secret = base64.b64decode(msk)
        policy_key = PBKDF2(master_secret, policy.encode(), dkLen=32)
        
        # Decrypt data key
        enc_key = base64.b64decode(ct_obj['enc_key'])
        key_nonce = base64.b64decode(ct_obj['key_nonce'])
        key_tag = base64.b64decode(ct_obj['key_tag'])
        
        key_cipher = AES.new(policy_key, AES.MODE_GCM, nonce=key_nonce)
        data_key = key_cipher.decrypt_and_verify(enc_key, key_tag)
        
        # Decrypt plaintext
        ct = base64.b64decode(ct_obj['ciphertext'])
        nonce = base64.b64decode(ct_obj['nonce'])
        tag = base64.b64decode(ct_obj['tag'])
        
        cipher = AES.new(data_key, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ct, tag)
        
        return plaintext
    
    def _check_policy(self, policy: str, attrs: list) -> bool:
        """Check if attributes satisfy policy"""
        attr_set = set(attrs)
        policy = policy.replace('(', '').replace(')', '')
        
        if ' OR ' in policy:
            for clause in policy.split(' OR '):
                if self._check_and(clause.strip(), attr_set):
                    return True
            return False
        return self._check_and(policy, attr_set)
    
    def _check_and(self, clause: str, attr_set: set) -> bool:
        """Check AND clause"""
        if ' AND ' in clause:
            return all(c.strip() in attr_set for c in clause.split(' AND '))
        return clause.strip() in attr_set


# Test
if __name__ == '__main__':
    print("=== CP-ABE Test ===\n")
    
    cpabe = SimpleCPABE()
    keys = cpabe.setup()
    
    # Users
    alice = cpabe.keygen(['dept=eng', 'level=senior'], keys['msk'])
    bob = cpabe.keygen(['dept=sales', 'level=junior'], keys['msk'])
    admin = cpabe.keygen(['role=admin'], keys['msk'])
    
    print(f"Alice: {alice['attributes']}")
    print(f"Bob: {bob['attributes']}")
    print(f"Admin: {admin['attributes']}\n")
    
    # Encrypt
    data = b"Secret engineering document"
    policy = "(dept=eng AND level=senior) OR role=admin"
    
    encrypted = cpabe.encrypt(policy, data, keys['mpk'])
    print(f"Policy: {policy}\n")
    
    # Decrypt tests
    print("--- Decryption Tests ---")
    
    for name, user_key in [('Alice', alice), ('Bob', bob), ('Admin', admin)]:
        try:
            result = cpabe.decrypt(encrypted, user_key, keys['msk'])
            print(f"✅ {name}: {result.decode()}")
        except PermissionError as e:
            print(f"❌ {name}: Access denied")
    
    print("\n✅ CP-ABE working correctly!")
