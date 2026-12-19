from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta, timezone
from typing import Any
import os

SECRET_KEY = os.getenv("SECRET_KEY", "E855822F3DDBCA25CE75A7BBC0B0073C")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Сгенерировать хеш для заданного пароля"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Сравннить веденый пароль с хэш паролем"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict[Any, Any]) -> str:
    """Создает JWT токен"""
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

def decode_token(token: str) -> dict[str, Any]:
    """Раскодировка токена"""
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload