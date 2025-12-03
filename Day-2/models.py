from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base, engine

# ============================================
# MODEL DEFINITION
# ============================================

class User(Base):
    """
    User Model - Repräsentiert die 'users' Tabelle.
    
    Jede Column entspricht einer Spalte in der Datenbank:
    - id: Primary Key (eindeutig, auto-increment)
    - username: String mit maximal 50 Zeichen, muss eindeutig sein
    - email: String mit maximal 100 Zeichen, muss eindeutig sein
    - is_active: Boolean mit Standardwert True
    - created_at: Zeitstempel, automatisch gesetzt
    """
    __tablename__ = "users"  # Name der Tabelle in der Datenbank
    
    # Primary Key (eindeutig, auto-increment, indexiert)
    id = Column(Integer, primary_key=True, index=True)
    
    # Username (eindeutig, Pflichtfeld, indexiert für schnelle Suche)
    username = Column(String(50), unique=True, nullable=False, index=True)
    
    # Email (eindeutig, Pflichtfeld)
    email = Column(String(100), unique=True, nullable=False)
    
    # Status (Boolean mit Standardwert)
    is_active = Column(Boolean, default=True)
    
    # Zeitstempel (automatisch von DB gesetzt)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        """String-Repräsentation für Debugging"""
        return f"""
            <User(id={self.id},
            username='{self.username}',
            email='{self.email}',
            is_active='{self.is_active}'
            created_at='{self.created_at}')>
        """
        
    def __str__(self):
        """String-Repräsentation für Debugging"""
        return f"""
            <User(id={self.id},
            username='{self.username}',
            email='{self.email}',
            is_active='{self.is_active}'
            created_at='{self.created_at}')>
        """
    
    
    
# ============================================
# MODELS MIT RELATIONSHIP
# ============================================

class Author(Base):
    """
    Author Model - Ein Autor kann viele Bücher haben.
    
    One-to-Many: Ein Author → Viele Books
    """
    __tablename__ = "authors"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    
    # Relationship: Ein Autor hat viele Bücher
    # back_populates verbindet mit Book.author
    books = relationship("Book", back_populates="author")
    
    def __repr__(self):
        return f"<Author(id={self.id}, name='{self.name}')>"


class Book(Base):
    """
    Book Model - Jedes Buch gehört zu einem Autor.
    
    Many-to-One: Viele Books → Ein Author
    """
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    
    # Foreign Key: Verweist auf authors.id
    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False)
    
    # Relationship: Jedes Buch gehört zu einem Autor
    # back_populates verbindet mit Author.books
    author = relationship("Author", back_populates="books")
    
    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}')>"
    
# ============================================
# TABELLEN ERSTELLEN
# ============================================

# create_all() erstellt alle Tabellen, die noch nicht existieren
# Existierende Tabellen werden nicht verändert
Base.metadata.create_all(bind=engine)

print("✓ Tabelle 'users' erstellt!")
print(f"✓ Datei: users_example.db")

# ============================================
# SQL-SCHEMA ANZEIGEN (optional)
# ============================================

# from sqlalchemy.schema import CreateTable

# # SQL CREATE TABLE Statement anzeigen
# create_table_sql = CreateTable(User.__table__).compile(engine)
# print("\nGeneriertes SQL:")
# print(create_table_sql)