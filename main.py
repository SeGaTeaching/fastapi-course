from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from models import User

# Tabellen erstellen
Base.metadata.create_all(bind=engine)

app = FastAPI()

# ====================================
# 0. PYDANTIC MODELS
# ====================================
class UserCreate(BaseModel):
    """Schema für User-Erstellung (Request)"""
    username: str
    email: EmailStr
    is_active: bool = True
    
class UserResponse(BaseModel):
    """Schema für User-Antwort (Response)"""
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True # SQLAlchemy Model → Pydantic
        
class UserUpdate(BaseModel):
    """Schema für User-Update (alle Felder optional)"""
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None
        
# ====================================
# 1. USER ANLEGEN
# ====================================
@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Erstellt einen neuen User.
    """
    # 1. Prüfen, ob Email bereits existiert
    existing_email = db.query(User).filter(User.email == user.email).first()
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # 2. User erstellen
    db_user = User(**user.model_dump())
    # 3. Zur DB hinzufügen und speichern
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

# ====================================
# 2. USER AUSLESEN
# ====================================

@app.get("/users", response_model=List[UserResponse])
def get_users(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Gibt eine Liste von Usern zurück (mit Pagination).
    - skip: Anzahl der zu überspringenden User (Standard: 0)
    - limit: Maximale Anzahl von Usern (Standard: 10, Max: 100)
    """
    if limit > 100:
        limit = 100
            
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Gibt einen einzelnen User zurück.
    """
    user = db.get(User, user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


# ====================================
# 3. USER AKTUALISIEREN - PUT
# ====================================

@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user: UserUpdate,
    db: Session = Depends(get_db)
):
    """
    Aktualisiert einen User.
    """
    # 1. User laden
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # 2. Attribute aktualisieren (nur die übergebenen)
    if user.username is not None:
        db_user.username = user.username
    if user.email is not None:
        db_user.email = user.email
    if user.is_active is not None:
        db_user.is_active = user.is_active
    
    # 3. Speichern
    db.commit()
    db.refresh(db_user)
    
    return db_user


# ====================================
# 4. USER LÖSCHEN
# ====================================
@app.delete("/users/{user_id}", status_code=200, response_model=UserResponse)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Löscht einen User.
    
    Returns:
        204 No Content bei Erfolg
    """
    # 1. User laden
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    response_user = db_user
    
    # 2. User löschen
    db.delete(db_user)
    db.commit()
    
    # 3. Gebe gelöschten User nochmal zurück(204)
    return response_user