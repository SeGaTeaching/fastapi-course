from datetime import timedelta
from typing import Optional, List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from models import User, Todo
from schemas import UserCreate, UserResponse, Token, TodoCreate, TodoResponse, TodoUpdate
from auth import hash_password, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from dependencies import get_current_user


# Tabellen erstellen
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Todo App mit Authentifizierung")


# ===============================================
# CREATE USER - HASH PASSWORD
# ===============================================

@app.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Registriert einen neuen Benutzer.
    """
    # 1. Prüfe, ob Username bereits existiert
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username bereits vergeben"
        )
    
    # 2. Prüfe, ob Email bereits existiert
    existing_email = db.query(User).filter(User.email == user_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="E-Mail-Adresse bereits registriert"
        )
    
    # 3. Hashe das Passwort
    hashed_password = hash_password(user_data.password)
    
    # 4. Erstelle User-Objekt
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password
    )
    
    # 5. Speichere in Datenbank
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

# ===============================================
# LOGIN USER - GENERATE TOKEN
# ===============================================
@app.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login-Endpoint: Authentifiziert User und gibt JWT Token zurück.
    """
    # 1. Suche User in Datenbank
    user = db.query(User).filter(User.username == form_data.username).first()
    
    # 2. Prüfe, ob User existiert
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ungültige Credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Verifiziere Passwort
    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ungültige Credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 4. Prüfe, ob Account aktiv ist
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account deaktiviert"
        )
    
    # 5. Erstelle JWT Token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    # 6. Gib Token zurück (OAuth2-Standard-Format)
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
    

# ===============================================
# PROTECTED ENDPOINT
# ===============================================
@app.get("/users/me", response_model=UserResponse)
def read_current_user(current_user: User = Depends(get_current_user)):
    """
    Gibt Informationen über den aktuell eingeloggten User zurück.
    """
    return current_user


# ===============================================
# PROTECTED ENDPOINT + CRUD mit TODOs
# ===============================================

# Todos anlegen
# ----------------
@app.post("/todos", response_model=TodoResponse)
def create_todo(
    todo_data: TodoCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Erstellt ein neues Todo für den aktuellen User.
    """
    # Erstelle Todo mit user_id
    db_todo = Todo(
        **todo_data.model_dump(),
        user_id=current_user.id  # Automatisch vom Token
    )
    
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    
    return db_todo


# Todos abrufen
# ----------------
@app.get("/todos", response_model=List[TodoResponse])
def get_my_todos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    completed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 10
):
    """
    Gibt alle Todos des aktuellen Users zurück.
    """
    query = db.query(Todo).filter(Todo.user_id == current_user.id)
    
    # Optional: Filter nach completed
    if completed is not None:
        query = query.filter(Todo.completed == completed)
    
    todos = query.offset(skip).limit(limit).all()
    return todos

# Todo einzeln abrufen
# ---------------------
@app.get("/todos/{todo_id}", response_model=TodoResponse)
def get_single_todo(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Gibt ein einzelnes Todo zurück, aber NUR wenn es dem aktuellen User gehört.
    """
    # Wir suchen nach der ID des Todos UND der ID des Users
    todo = db.query(Todo).filter(
        Todo.id == todo_id,
    ).first()
    
    # Wenn das Todo nicht existiert ODER einem anderen User gehört,
    # gibt .first() einfach None zurück.
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo nicht gefunden"
        )
    
    if todo.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Keine Berechtigung für dieses Todo"
        )
        
    return todo


# Todo aktualisieren
# ---------------------
@app.put("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Aktualisiert ein Todo.
    Nur der Owner kann sein Todo aktualisieren.
    """
    # 1. Todo laden
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo nicht gefunden")
    
    # 2. Ownership-Check
    if db_todo.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Keine Berechtigung für dieses Todo"
        )
    
    # 3. Aktualisieren
    for key, value in todo_data.model_dump(exclude_unset=True).items():
        setattr(db_todo, key, value)
    
    db.commit()
    db.refresh(db_todo)
    
    return db_todo

# Todo löschen
# ---------------------
@app.delete("/todos/{todo_id}", status_code=status.HTTP_200_OK)
def delete_todo(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Löscht ein Todo.
    Nur der Owner kann sein Todo löschen.
    """
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo nicht gefunden")
    
    if db_todo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Keine Berechtigung")
    
    db.delete(db_todo)
    db.commit()
    
    return {"success": f"Todo <{db_todo.title}> wurde gelöscht"}


@app.get("/show-stuff/{todo_id}")
def show_stuff(
    todo_id: int,
    db: Session = Depends(get_db)
):
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    
    return {"user": f"{db_todo.user}"}
    