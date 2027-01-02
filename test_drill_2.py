from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()

# Very simple route
@app.get("/hello")
def say_hello():
    return {"message": "Hello Emil"}

# Another route
@app.get("/multiply/{a}/{b}")
def multiply(a: int, b: int):
    return {"result": a * b}

# Very simple test
client = TestClient(app)
def test_say_hello():
    response = client.get("/hello")
    assert response.json() == {"message": "Hello Emil"}

# First tests lines
def test_multiply_positive():
    response = client.get("/multiply/4/5")
    assert response.status_code == 200
    assert response.json() == {"result": 20}

# Second tests lines
def test_multiply_zero():
    response = client.get("/multiply/7/0")
    assert response.status_code == 200
    assert response.json() == {"result": 0}

# Error-Handling test
def test_multiply_invalid_input():
    response = client.get("/multiply/abc/5")
    assert response.status_code == 422

# Query-Parameter route
@app.get("/greet")
def greet(name: str = "Guest"):
    return {"greeting": f"Hello, {name}!"}    

def test_greet_custom():
    response = client.get("/greet?name=Emil")
    assert response.status_code == 200
    assert response.json() == {"greeting": "Hello, Emil!"}

def test_greet_default():
    response = client.get("/greet")
    assert response.status_code == 200
    assert response.json() == {"greeting": "Hello, Guest!"}

# Define a Small BaseModel & POST Route
class Item(BaseModel):
    name: str
    price: float

@app.post("/items")
def create_item(item: Item):
    return {"received": item.name, "total": item.price}

# Write TestClient POSTS Test
def test_create_item():
    response = client.post("/items", json={"name": "Keyboard", "price": 1200.0})
    assert response.status_code == 200
    assert response.json() == {"received": "Keyboard", "total": 1200.0}