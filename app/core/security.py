# app/core/security.py
import json
import hashlib
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
from Crypto.Cipher import AES
from jose import jwt

# Настройки JWT (в реальном приложении берутся из app.core.config.settings)
SECRET_KEY = "SUPER_SECRET_KEY_FOR_JWT_SIGNING"  # Замените на settings.SECRET_KEY
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)

def get_password_hash(password: str) -> str:
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def generate_key_file(user_id: int, role: str, username: str) -> bytes:
    encryption_key = hashlib.sha256(username.encode("utf-8")).digest()
    payload = json.dumps({"user_id": user_id, "role": role}).encode("utf-8")
    cipher = AES.new(encryption_key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(payload)
    return cipher.nonce + ciphertext + tag

def decrypt_key_file(key_file_content: bytes, username: str) -> dict:
    if len(key_file_content) < 28:
        raise ValueError("Некорректный размер ключа-файла.")
        
    encryption_key = hashlib.sha256(username.encode("utf-8")).digest()
    
    iv = key_file_content[:12]
    tag = key_file_content[-16:]
    ciphertext = key_file_content[12:-16]
    
    cipher = AES.new(encryption_key, AES.MODE_GCM, nonce=iv)
    try:
        decrypted_data = cipher.decrypt_and_verify(ciphertext, tag)
        return json.loads(decrypted_data.decode("utf-8"))
    except (ValueError, KeyError) as e:
        raise ValueError("Ошибка расшифровки: неверный пароль или файл поврежден.") from e

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Генерация Access JWT токена."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict) -> str:
    """Генерация Refresh JWT токена."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)