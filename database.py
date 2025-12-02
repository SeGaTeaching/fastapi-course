from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# ============================================
# 1. DATABASE URL
# ============================================

# SQLite (Datei-basiert, keine Installation nötig)
DATABASE_URL = "sqlite:///./example.db"

# Alternativen:
# MySQL: "mysql+pymysql://user:password@localhost:3306/database"
# PostgreSQL: "postgresql://user:password@localhost:5432/database"

# ============================================
# 1.5. ENGINE
# ============================================

# Engine verwaltet die Verbindung zur Datenbank
# connect_args nur für SQLite (erlaubt Multi-Threading)
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Nur für SQLite
    echo=True  # Zeigt alle SQL-Queries in der Konsole
)

# ============================================
# 2. SESSION FACTORY
# ============================================

# SessionLocal erstellt neue Database Sessions
# autocommit=False: Änderungen müssen explizit committed werden
# autoflush=False: Änderungen werden nicht automatisch zur DB geschickt
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ============================================
# 3. BASE CLASS
# ============================================

# Base ist die Basisklasse für alle Models
# Alle Models erben von Base
Base = declarative_base()

# ============================================
# 4. DEPENDENCY INJECTION
# ============================================

def get_db():
    """
    Dependency für FastAPI Endpoints.
    
    Erstellt eine neue Session für jeden Request und
    schließt sie automatisch nach dem Request.
    
    Usage in FastAPI:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            items = db.query(Item).all()
            return items
    """
    db = SessionLocal()
    try:
        # Session wird an Endpoint übergeben
        yield db
    finally:
        # Session wird immer geschlossen (auch bei Exceptions)
        db.close()
        

# ============================================
# VERWENDUNG (Beispiel)
# ============================================

if __name__ == "__main__":
    print("Database Setup erstellt!")
    print(f"DATABASE_URL: {DATABASE_URL}")
    print(f"Engine: {engine}")
    print(f"SessionLocal: {SessionLocal}")
    print(f"Base: {Base}")