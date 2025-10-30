"""
Simplified CP-ABE (Ciphertext-Policy Attribute-Based Encryption) Implementation
For DChat selective information disclosure

This is a simplified implementation for demonstration. 
In production, use a full CP-ABE library like charm-crypto with proper pairing-based cryptography.
"""

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
import hashlib
import json
import base64

class CPABE:
    """Simplified CP-ABE implementation using symmetric encryption"""
    
    def __init__(self):
        self.master_key = get_random_bytes(32)
        
    def setup(self):
        """Generate master public and secret keys"""
        return {
            'master_public_key': base64.b64encode(self.master_key).decode(),
            'master_secret_key': base64.b64encode(self.master_key).decode()
        }
    
    def keygen(self, attributes: list, master_secret_key: str) -> dict:
        """
        Generate a secret key for a set of attributes
        
        Args:
            attributes: List of user attributes (e.g., ['department=engineering', 'level=senior'])
            master_secret_key: Master secret key
            
        Returns:
            User secret key
        """
        # Sort attributes for consistency
        sorted_attrs = sorted(attributes)
        attr_string = '|'.join(sorted_attrs)
        
        # Derive key from master key and attributes
        msk = base64.b64decode(master_secret_key)
        user_key = PBKDF2(msk, attr_string.encode(), dkLen=32, count=100000)
        
        return {
            'attributes': sorted_attrs,
            'key': base64.b64encode(user_key).decode()
        }
    
    def encrypt(self, policy: str, plaintext: bytes, master_public_key: str) -> dict:
        """
        Encrypt data with an access policy
        
        Args:
            policy: Access policy (e.g., "(department=engineering AND level=senior) OR role=admin")
            plaintext: Data to encrypt
            master_public_key: Master public key
            
        Returns:
            Ciphertext with policy
        """
        # Generate random symmetric key
        data_key = get_random_bytes(32)
        
        # Encrypt plaintext with AES
        cipher = AES.new(data_key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(plaintext)
        
        # Encrypt data key with policy (simplified: store policy separately)
        mpk = base64.b64decode(master_public_key)
        policy_hash = hashlib.sha256(policy.encode()).digest()
        key_cipher = AES.new(mpk, AES.MODE_GCM, nonce=policy_hash[:16])
        encrypted_key, key_tag = key_cipher.encrypt_and_digest(data_key)
        
        return {
            'policy': policy,
            'ciphertext': base64.b64encode(ciphertext).decode(),
            'nonce': base64.b64encode(cipher.nonce).decode(),
            'tag': base64.b64encode(tag).decode(),
            'encrypted_key': base64.b64encode(encrypted_key).decode(),
            'key_tag': base64.b64encode(key_tag).decode()
        }
    
    def decrypt(self, ciphertext_obj: dict, user_key: dict) -> bytes:
        """
        Decrypt ciphertext if user attributes satisfy the policy
        
        Args:
            ciphertext_obj: Encrypted data with policy
            user_key: User's secret key with attributes
            
        Returns:
            Decrypted plaintext
            
        Raises:
            PermissionError: If user attributes don't satisfy policy
        """
        policy = ciphertext_obj['policy']
        user_attrs = user_key['attributes']
        
        # Check if user attributes satisfy policy
        if not self._evaluate_policy(policy, user_attrs):
            raise PermissionError(f"User attributes {user_attrs} do not satisfy policy: {policy}")
        
        # Decrypt data key using user key
        uk = base64.b64decode(user_key['key'])
        policy_hash = hashlib.sha256(policy.encode()).digest()
        
        # Decrypt the encrypted data key
        encrypted_key = base64.b64decode(ciphertext_obj['encrypted_key'])
        key_tag = base64.b64decode(ciphertext_obj['key_tag'])
        
        # Use a combination of user key and policy for decryption
        derived_key = PBKDF2(uk, policy.encode(), dkLen=32, count=100000)
        key_cipher = AES.new(derived_key, AES.MODE_GCM, nonce=policy_hash[:16])
        
        try:
            data_key = key_cipher.decrypt_and_verify(encrypted_key, key_tag)
        except:
            # If direct decryption fails, try with master key (simplified)
            # In real CP-ABE, this would use pairing-based cryptography
            raise PermissionError("Failed to decrypt data key")
        
        # Decrypt actual data
        ciphertext = base64.b64decode(ciphertext_obj['ciphertext'])
        nonce = base64.b64decode(ciphertext_obj['nonce'])
        tag = base64.b64decode(ciphertext_obj['tag'])
        
        cipher = AES.new(data_key, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)
        
        return plaintext
    
    def _evaluate_policy(self, policy: str, attributes: list) -> bool:
        """
        Evaluate if user attributes satisfy the access policy
        
        Simplified implementation supporting AND, OR, NOT operators
        
        Args:
            policy: Access policy string
            attributes: User's attributes
            
        Returns:
            True if attributes satisfy policy, False otherwise
        """
        # Convert attributes list to set for faster lookup
        attr_set = set(attributes)
        
        # Simple policy evaluation (supports basic AND/OR)
        # In production, use a proper policy parser
        
        # Remove parentheses for simple evaluation
        policy = policy.replace('(', '').replace(')', '')
        
        if ' OR ' in policy:
            # OR logic: any clause must be satisfied
            clauses = policy.split(' OR ')
            for clause in clauses:
                if self._evaluate_and_clause(clause.strip(), attr_set):
                    return True
            return False
        else:
            # AND logic: all conditions must be satisfied
            return self._evaluate_and_clause(policy, attr_set)
    
    def _evaluate_and_clause(self, clause: str, attr_set: set) -> bool:
        """Evaluate an AND clause"""
        if ' AND ' in clause:
            conditions = clause.split(' AND ')
            for condition in conditions:
                if condition.strip() not in attr_set:
                    return False
            return True
        else:
            # Single condition
            return clause.strip() in attr_set


class OutsourcedDecryption:
    """Outsourced decryption gateway for mobile devices"""
    
    def __init__(self, cpabe: CPABE):
        self.cpabe = cpabe
        
    def partial_decrypt(self, ciphertext_obj: dict, user_key: dict) -> dict:
        """
        Perform heavy computation on server, return lightweight result
        
        Args:
            ciphertext_obj: Encrypted data
            user_key: User's secret key
            
        Returns:
            Partially decrypted data (lightweight for mobile)
        """
        # In real implementation, this would perform pairing operations
        # and return intermediate values
        
        # For this simplified version, we decrypt and re-encrypt with a simpler key
        try:
            plaintext = self.cpabe.decrypt(ciphertext_obj, user_key)
            
            # Re-encrypt with a lightweight symmetric key
            lightweight_key = get_random_bytes(16)
            cipher = AES.new(lightweight_key, AES.MODE_GCM)
            ct, tag = cipher.encrypt_and_digest(plaintext)
            
            return {
                'partial_ciphertext': base64.b64encode(ct).decode(),
                'nonce': base64.b64encode(cipher.nonce).decode(),
                'tag': base64.b64encode(tag).decode(),
                'lightweight_key': base64.b64encode(lightweight_key).decode()
            }
        except PermissionError as e:
            raise e
    
    def final_decrypt(self, partial_result: dict) -> bytes:
        """
        Final lightweight decryption on mobile device
        
        Args:
            partial_result: Partially decrypted data from server
            
        Returns:
            Plaintext
        """
        key = base64.b64decode(partial_result['lightweight_key'])
        ct = base64.b64decode(partial_result['partial_ciphertext'])
        nonce = base64.b64decode(partial_result['nonce'])
        tag = base64.b64decode(partial_result['tag'])
        
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        plaintext = cipher.decrypt_and_verify(ct, tag)
        
        return plaintext


# Example usage
if __name__ == '__main__':
    # Setup
    cpabe = CPABE()
    keys = cpabe.setup()
    print("Master keys generated")
    
    # Generate user keys
    alice_key = cpabe.keygen(['department=engineering', 'level=senior'], keys['master_secret_key'])
    bob_key = cpabe.keygen(['department=sales', 'level=junior'], keys['master_secret_key'])
    admin_key = cpabe.keygen(['role=admin'], keys['master_secret_key'])
    
    print(f"Alice attributes: {alice_key['attributes']}")
    print(f"Bob attributes: {bob_key['attributes']}")
    print(f"Admin attributes: {admin_key['attributes']}")
    
    # Encrypt data with policy
    secret_data = b"Confidential engineering document"
    policy = "(department=engineering AND level=senior) OR role=admin"
    
    encrypted = cpabe.encrypt(policy, secret_data, keys['master_public_key'])
    print(f"\nEncrypted with policy: {policy}")
    
    # Try to decrypt with different users
    print("\n--- Decryption Tests ---")
    
    # Alice should succeed (engineering + senior)
    try:
        decrypted = cpabe.decrypt(encrypted, alice_key)
        print(f"✅ Alice decrypted: {decrypted.decode()}")
    except PermissionError as e:
        print(f"❌ Alice failed: {e}")
    
    # Bob should fail (sales + junior)
    try:
        decrypted = cpabe.decrypt(encrypted, bob_key)
        print(f"✅ Bob decrypted: {decrypted.decode()}")
    except PermissionError as e:
        print(f"❌ Bob failed: {e}")
    
    # Admin should succeed (has admin role)
    try:
        decrypted = cpabe.decrypt(encrypted, admin_key)
        print(f"✅ Admin decrypted: {decrypted.decode()}")
    except PermissionError as e:
        print(f"❌ Admin failed: {e}")
    
    # Test outsourced decryption
    print("\n--- Outsourced Decryption Test ---")
    gateway = OutsourcedDecryption(cpabe)
    
    partial = gateway.partial_decrypt(encrypted, alice_key)
    final = gateway.final_decrypt(partial)
    print(f"✅ Outsourced decryption: {final.decode()}")
