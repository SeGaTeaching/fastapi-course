from datetime import datetime, timedelta, timezone
from typing import Optional
from passlib.context import CryptContext
import jwt

# ============================
# PASSWORD HASHING CODE
# ============================

# Konfiguration: bcrypt mit automatischem Salt
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def hash_password(password: str) -> str:
    """
    Hasht ein Passwort mit bcrypt.
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifiziert ein Passwort gegen einen Hash.
    """
    return pwd_context.verify(plain_password, hashed_password)

# ============================
# JWT TOKEN CODE
# ============================

# ⚠️ WICHTIG: In Production als Environment Variable!
SECRET_KEY = "608e0b7ba4c1ff932338d04664146b27d1a755f0015ab218998a6077b8c37d9b"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    
    # MODERN: Verwende timezone.utc statt utcnow()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    try:
        # Bei PyJWT heißt die Exception anders
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:  # Geänderte Exception Klasse
        return None