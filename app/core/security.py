from passlib.context import CryptContext
from jose import JWTError, jwt
import os
from datetime import datetime, timedelta

# Use bcrypt_sha256 to avoid bcrypt's 72-byte password limit (pre-hashes with SHA-256).
pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")

ALGORITHM = "HS256"
SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me")
ACCESS_TOKEN_EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", "1440"))  # 24h

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)

def create_access_token(*, user_id: int, organization_id: int):
    payload = {
        "sub": str(user_id),
        "org_id": int(organization_id),
        "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRES_MINUTES),
    }
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def create_token(user_id: int):
    # Backwards-compatible wrapper (prefer create_access_token).
    return create_access_token(user_id=user_id, organization_id=0)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET, algorithms=[ALGORITHM])
    except JWTError as e:
        raise ValueError("Invalid token") from e