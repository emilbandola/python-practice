from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

# Very simple route
@app.get("/hello")
def say_hello():
    return {"message": "Hello Emil"}

# Very simple test
client = TestClient(app)
def test_say_hello():
    response = client.get("/hello")
    assert response.json() == {"message": "Hello Emil"}