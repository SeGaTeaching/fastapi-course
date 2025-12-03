from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List
  
# ============================================================================
# Todo Schemas
# ============================================================================

class TodoCreate(BaseModel):
    """Schema für Todo-Erstellung."""
    title: str = Field(..., min_length=1, max_length=200)
    completed: bool = False


class TodoUpdate(BaseModel):
    """Schema für Todo-Update (alle Felder optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    completed: Optional[bool] = None


class TodoResponse(BaseModel):
    """Schema für Todo-Antworten."""
    id: int
    title: str
    completed: bool
    user_id: int
    
    class Config:
        from_attributes = True

# ============================================================================
# USER Schemas
# ============================================================================
        
class UserCreate(BaseModel):
    """Schema für User-Registrierung."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr  # Validiert E-Mail-Format automatisch
    password: str = Field(..., min_length=8)

class UserResponse(BaseModel):
    """Schema für User-Antworten (ohne Passwort!)."""
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
    
    todos: List[TodoResponse] = []
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    """Schema für Token-Response."""
    access_token: str
    token_type: str