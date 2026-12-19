from fastapi.testclient import TestClient
from services.api.main import app
client=TestClient(app)
def test_health():
    assert client.get("/health").json()["mode"]=="demo"
def test_agents():
    assert len(client.get("/agents").json())==5
def test_create_task():
    response=client.post("/tasks",json={"title":"Analisar repositório"})
    assert response.status_code==201
    task=response.json()
    assert task["status"]=="queued"
    assert client.get("/tasks/"+task["id"]).status_code==200
def test_invalid_task():
    assert client.post("/tasks",json={"title":"x"}).status_code==422
