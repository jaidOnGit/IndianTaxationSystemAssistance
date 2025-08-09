from datetime import datetime, timedelta, timezone

class AdminTokenGenerator:
    def __init__(self, secret_key, algorithm="HS256", expire_minutes=10):
        from jose import jwt
        self.jwt = jwt
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expire_minutes = expire_minutes

    def generate(self):
        expire = datetime.now(timezone.utc) + timedelta(minutes=self.expire_minutes)
        payload = {"role": "admin", "exp": expire}
        token = self.jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        print(token)
        print(f"[DEBUG] SECRET_KEY used for token generation: {self.secret_key}")
        print(f"[INFO] Token expires at (UTC): {expire.isoformat()}")
        return token

if __name__ == "__main__":
    print("All the best, am running our project!")
    generator = AdminTokenGenerator(secret_key="secret")
    generator.generate()
