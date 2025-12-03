from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
from models import User
from auth import decode_access_token

# OAuth2-Schema: Token wird von /login Endpoint geholt
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Extrahiert den aktuellen User aus dem JWT Token.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # 1. Token dekodieren
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    # 2. Username aus Payload extrahieren
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception
    
    # 3. User aus Datenbank laden
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    
    # 4. Prüfe, ob Account aktiv ist
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account deaktiviert"
        )
    
    return user