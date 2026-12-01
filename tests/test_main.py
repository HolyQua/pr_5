import pytest
from fastapi.testclient import TestClient

from src.main import app, items_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    items_db.clear()
    yield
    items_db.clear()


def test_root():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"message": "Hello, QA!"}


@pytest.mark.parametrize(
    "item_data, expected_msg",
    [
        ({"name": "Laptop", "price": 999.99}, "Item Laptop created"),
        ({"name": "Phone", "price": 499.5}, "Item Phone created"),
        ({"name": "Tablet", "price": 300.0}, "Item Tablet created"),
    ],
)
def test_create_item(item_data, expected_msg):
    r = client.post("/items/", json=item_data)
    assert r.status_code == 201
    assert r.json()["message"] == expected_msg


def test_create_duplicate_item():
    payload = {"name": "Laptop", "price": 999.99}
    client.post("/items/", json=payload)
    r = client.post("/items/", json=payload)
    assert r.status_code == 400
    assert r.json()["detail"] == "Item already exists"


def test_get_item():
    client.post("/items/", json={"name": "Laptop", "price": 999.99})
    r = client.get("/items/Laptop")
    assert r.status_code == 200
    assert r.json() == {"name": "Laptop", "price": 999.99}


def test_get_non_existent_item():
    r = client.get("/items/Nonexistent")
    assert r.status_code == 404
    assert r.json()["detail"] == "Item not found"


def test_get_all_items():
    client.post("/items/", json={"name": "A", "price": 1.0})
    client.post("/items/", json={"name": "B", "price": 2.0})
    r = client.get("/items/")
    assert r.status_code == 200
    assert isinstance(r.json(), list)
    assert len(r.json()) == 2


def test_delete_item():
    client.post("/items/", json={"name": "Laptop", "price": 999.99})
    r = client.delete("/items/Laptop")
    assert r.status_code == 200
    assert r.json()["message"] == "Item Laptop deleted"
    assert client.get("/items/Laptop").status_code == 404


def test_delete_non_existent_item():
    r = client.delete("/items/Nope")
    assert r.status_code == 404
    assert r.json()["detail"] == "Item not found"
