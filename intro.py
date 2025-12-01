from typing import Optional
from fastapi import FastAPI, Request

# FastAPI-Instanz erstellen
# Dies ist das zentrale Objekt der Anwendung
app = FastAPI()

# Route definieren: GET-Request auf "/"
# Der Decorator @app.get() registriert die Funktion als Endpoint
@app.get("/")
async def root():
    """
    Root-Endpoint der API.
    
    Returns:
        dict: Wird automatisch zu JSON konvertiert
    """
    return {"message": "Hello World"}

# Path Parameter
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """
    Gibt User-Informationen zurück.
    
    Args:
        user_id: ID des Users (aus der URL extrahiert)
        Type Hint 'int' sorgt für automatische Validierung
        
    Returns:
        dict: User-Daten
    """
    return {
        "user_id": user_id,
        "username": f"user_{user_id}",
        "email": f"user{user_id}@example.com"
    }
    
# Mehrere Path Parameter
@app.get("/users/{user_id}/posts/{post_id}")
async def get_user_post(user_id: int, post_id: int):
    """
    Gibt einen bestimmten Post eines Users zurück.
    
    Args:
        user_id: ID des Users
        post_id: ID des Posts
        
    Returns:
        dict: Post-Daten
    """
    return {
        "user_id": user_id,
        "post_id": post_id,
        "title": f"Post {post_id} von User {user_id}",
        "content": "Lorem ipsum dolor sit amet..."
    }

# ------------------------   
# Query Parameter
# ------------------------
@app.get("/queries")
# Achtung bei Parameter-Deklarierung: Positionals VOR Keywords
async def get_queries(city: str, name: str = "unknown", age: int = 20):
    return {
        "name": name,
        "city": city,
        "age": age
    }

# Unbestimmte Anzahl von Query Parametern mit Request Klasse
@app.get("/parameter_test")
def para_test(request: Request):
    return dict(request.query_params)

# Sinnvolle Nutzung von Query Parametern
# ----------------------------------------

# Simulierte Datenbank
items_db = [{"name": f"Item {i}", "price": i * 10} for i in range(1, 51)]

@app.get("/items")
async def get_items(skip: int = 0, limit: int = 10):
    """
    Gibt eine Liste von Items mit Pagination zurück.
    
    Args:
        skip: Anzahl zu überspringender Items (Standard: 0)
        limit: Maximale Anzahl zurückzugebender Items (Standard: 10)
        
    Returns:
        dict: Paginierte Liste von Items
        
    Beispiele:
        /items -> Erste 10 Items
        /items?skip=10&limit=5 -> Items 11-15
    """
    return {
        "skip": skip,
        "limit": limit,
        "total": len(items_db),
        "items": items_db[skip - 1 : skip - 1 + limit]
    }
    
# Optionale Query Parameter
@app.get("/items/{item_id}")
async def read_item(item_id: int, q: Optional[str] = None): 
    """ 
    Gibt ein Item zurück, optional mit Suchfilter. 
    """ 
    result = {"item_id": item_id} 
    if q: 
        result.update({"q": q}) 
    return result



