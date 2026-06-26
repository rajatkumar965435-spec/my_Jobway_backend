from datetime import datetime, timezone, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
import os
import hashlib
import bcrypt
# import timezone
SECRET_KEY = os.getenv("JWT_SECRET") or "secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# def hash_password(password: str):
#     return pwd_context.hash(password)

# def verify_password(plain, hashed):
#     return pwd_context.verify(plain, hashed)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
def decode_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None

# import hashlib
# import bcrypt

def hash_password(password: str) -> str:
    # Step 1: SHA-256 the password (returns 32 bytes)
    sha_hash = hashlib.sha256(password.encode('utf-8')).digest()
    # Step 2: bcrypt the SHA-256 hash
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(sha_hash, salt)
    return hashed.decode('utf-8')  # store as string

def verify_password(plain_password: str, hashed_password: str) -> bool:
    sha_hash = hashlib.sha256(plain_password.encode('utf-8')).digest()
    return bcrypt.checkpw(sha_hash, hashed_password.encode('utf-8'))