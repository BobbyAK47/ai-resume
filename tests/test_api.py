from fastapi.testclient import TestClient

from Task1 import app

client = TestClient(app)


def test_app_startup():
    assert app is not None


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code in [200, 404]


def test_openapi_endpoint():
    response = client.get("/openapi.json")

    assert response.status_code == 200


def test_docs_endpoint():
    response = client.get("/docs")

    assert response.status_code == 200