# utils/auth.py
from fastapi import Header, HTTPException
from jose import JWTError, jwt
from datetime import datetime, timedelta
import os


class EncryptionManager:
    def __init__(self, key):
        from cryptography.fernet import Fernet
        self.cipher = Fernet(key)

    def encrypt(self, value: str) -> str:
        return self.cipher.encrypt(value.encode()).decode()

    def decrypt(self, value: str) -> str:
        return self.cipher.decrypt(value.encode()).decode()

class AuthManager:
    def __init__(self, secret_key, algorithm="HS256", expire_minutes=60):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expire_minutes = expire_minutes

    def create_access_token(self, data: dict):
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.expire_minutes)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, x_token: str):
        try:
            payload = jwt.decode(x_token, self.secret_key, algorithms=[self.algorithm])
            if payload.get("role") != "admin":
                raise Exception("Not authorized")
            return payload
        except JWTError:
            raise Exception("Invalid token")

SECRET_KEY = os.getenv("JWT_SECRET", "supersecretkey")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

auth_manager = AuthManager(SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES)

def create_access_token(data: dict):
    return auth_manager.create_access_token(data)

def verify_token(x_token: str = Header(...)):
    print(f"[DEBUG] SECRET_KEY used for JWT: {SECRET_KEY}")  # Debug print
    return auth_manager.verify_token(x_token)
