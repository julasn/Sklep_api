import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal, engine
from app import models

models.Base.metadata.drop_all(bind=engine)
models.Base.metadata.create_all(bind=engine)

client = TestClient(app)

@pytest.fixture(scope="function")
def db_session():
    """
         Funkcja do połączenia z bazą danych
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_create_product(db_session):
    """Funkcja testująca tworzenie produktu"""
    response = client.post("/products", json={
        "name": "Test Produkt",
        "description": "Opis testowy",
        "price": 9.99,
        "quantity": 5
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Produkt"
    assert data["quantity"] == 5

def test_read_products(db_session):
    """Funkcja testująca pobieranie listy produktów"""
    response = client.get("/products")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_update_product(db_session):
    """Funkcja testująca edycję produktu"""
    response = client.post("/products", json={
        "name": "Do zmiany",
        "description": "Stary opis",
        "price": 5.5,
        "quantity": 3
    })
    product_id = response.json()["id"]

    response = client.put(f"/products/{product_id}", json={
        "name": "Zmieniony",
        "description": "Nowy opis",
        "price": 7.5,
        "quantity": 10
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Zmieniony"
    assert data["quantity"] == 10

def test_delete_product(db_session):
    """Funkcja testująca usuwanie produktu"""
    response = client.post("/products", json={
        "name": "Do usunięcia",
        "description": "Opis",
        "price": 3.3,
        "quantity": 1
    })
    product_id = response.json()["id"]

    response = client.delete(f"/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["quantity"] == 0 or "deleted" in data["name"]
