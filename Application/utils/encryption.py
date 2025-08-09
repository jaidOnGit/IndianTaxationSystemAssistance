# utils/encryption.py
from cryptography.fernet import Fernet

class EncryptionManager:
    def __init__(self, key):
        from cryptography.fernet import Fernet
        self.cipher = Fernet(key)

    def encrypt(self, value: str) -> str:
        return self.cipher.encrypt(value.encode()).decode()

    def decrypt(self, value: str) -> str:
        return self.cipher.decrypt(value.encode()).decode()
