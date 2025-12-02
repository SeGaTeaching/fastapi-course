from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr,  ConfigDict
from typing import Optional, List, Dict
from datetime import datetime, date
 
app = FastAPI() 
 
@app.post("/items_doof")
async def create_item_doof(data: dict): 
    """ 
    Erstellt ein neues Item. 
    Empfängt einen Dictionary als Request Body. 
    """ 
    # Manuelle Validierung erforderlich 
    if "name" not in data: 
        return {"error": "Field 'name' is required"} 
    if "price" not in data: 
        return {"error": "Field 'price' is required"} 
     
    # Typ-Validierung 
    if not isinstance(data["name"], str): 
        return {"error": "Field 'name' must be a string"} 
    if not isinstance(data["price"], (int, float)): 
        return {"error": "Field 'price' must be a number"} 
     
    # Business-Logik 
    item_dict = { 
        "name": data["name"], 
        "description": data.get("description", "Leer"),  # Optional 
        "price": data["price"], 
        "tax": data.get("tax")  # Optional 
    } 
     
    if item_dict["tax"]: 
        price_with_tax = item_dict["price"] + item_dict["tax"] 
        item_dict["price_with_tax"] = price_with_tax 
     
    return item_dict


@app.put("/items/{item_id}")
async def update_item(item_id: int, data: dict): 
    """ 
    Aktualisiert ein Item. 
    """ 
    # Manuelle Validierung 
    if "name" not in data or "price" not in data: 
        return {"error": "Fields 'name' and 'price' are required"} 
     
    return {"item_id": item_id, **data}

# ----------------------------------------------------------------------
# Pydantic
# ----------------------------------------------------------------------

# Beispiel Post von oben mit Pydantic
 
class Item(BaseModel): 
    """ 
    Pydantic Model für ein Item. 
    Definiert die Struktur und Typen der erwarteten Daten. 
    """ 
    name: str 
    description: Optional[str] = None 
    price: float 
    tax: Optional[float] = None 
 
@app.post("/items")
async def create_item(item: Item): 
    """ 
    Erstellt ein neues Item. 
    Validierung erfolgt automatisch durch Pydantic! 
    """ 
    item_dict = item.model_dump() 
    if item.tax: 
        price_with_tax = item.price + item.tax 
        item_dict.update({"price_with_tax": price_with_tax}) 
    return item_dict


# Pydantic Types
class Example(BaseModel): 
    # Primitive Typen 
    text: str 
    number: int 
    decimal: float 
    flag: bool 
     
    # Optional 
    optional_text: Optional[str] = None 
     
    # Collections 
    tags: List[str] 
    metadata: Dict[str, str] 
     
    # Datum und Zeit 
    created_at: datetime 
    birth_date: date


# Pydantic Fields (Bedingungen für die einzelnen Felder setzen) 
class Product(BaseModel):
    """
    Product Model mit Field Constraints.
    """
    name: str = Field(..., min_length=3, max_length=50)
    # ... bedeutet: Feld ist erforderlich
    
    price: float = Field(gt=0, le=1000000)
    # gt = greater than, le = less than or equal
    
    description: Optional[str] = Field(None, max_length=200)
    # Optional mit Standardwert None
    
    in_stock: bool = True
    

# Vollständige Validierung Beispiel 
class UserCreate(BaseModel): 
    """ 
    Model für User-Erstellung mit umfassender Validierung. 
    """ 
    username: str = Field(..., min_length=3, max_length=20) 
    email: EmailStr 
    password: str = Field(..., min_length=8) 
    age: Optional[int] = Field(None, ge=18, le=120)
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "username": "max_mustermann",
                    "email": "max@example.com",
                    "password": "secure_password_123",
                    "age": 25
                }
            ]
        }
    )
    
@app.post("/users")
async def create_user(user: UserCreate): 
    """ 
    Erstellt einen neuen User. 
    Alle Validierungen werden automatisch durchgeführt. 
    """ 
    return { 
        "message": "User created successfully", 
        "username": user.username, 
        "email": user.email,
        "dict": user.model_dump()
    }
    

# Response Models mit Pydantic
# ------------------------------

class ProductIn(BaseModel): 
    """Model für eingehende Item-Daten (Request Body).""" 
    name: str 
    description: Optional[str] = None 
    price: float 
    tax: Optional[float] = None 
 
class ProductOut(BaseModel): 
    """Model für ausgehende Item-Daten (Response).""" 
    name: str 
    price: float 
    price_with_tax: float 
 
@app.post("/products", response_model=ProductOut)
async def create_item(item: ProductIn): 
    """ 
    Erstellt ein Item und gibt nur ausgewählte Felder zurück. 
    """ 
    price_with_tax = item.price + (item.tax or 0)
    return ProductOut( 
        name=item.name, 
        price=item.price, 
        price_with_tax=price_with_tax
    ) 

# ----------------------------------
# Error Handling mit HTTPException
# ----------------------------------
items_db = { 
    1: {"name": "Item 1", "price": 10.0}, 
    2: {"name": "Item 2", "price": 20.0} 
} 
 
@app.get("/products/{item_id}")
async def read_product(item_id: int): 
    """ 
    Gibt ein Item zurück oder wirft einen 404-Fehler. 
    """ 
    if item_id not in items_db: 
        raise HTTPException( 
            status_code=404, 
            detail=f"Item with ID {item_id} not found" 
        ) 
    return items_db[item_id]