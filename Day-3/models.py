from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base, engine
from datetime import datetime, timezone

class User(Base):
    """
    User Model für Authentifizierung.
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(1000), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    
    # Relationships (werden später hinzugefügt)
    todos = relationship("Todo", back_populates="user")
    
class Todo(Base):
    __tablename__ = "todos"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    completed = Column(Boolean, default=False)
    
    # NEU: Foreign Key zu User
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="todos")
    
    # Tabellen erstellen
Base.metadata.create_all(bind=engine)