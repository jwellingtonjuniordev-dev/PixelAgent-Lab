import os
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient

_tmp=tempfile.TemporaryDirectory()
os.environ["PIXELAGENT_DB"]=str(Path(_tmp.name)/"test.sqlite3")
from services.api.main import app
client=TestClient(app)

def test_health():
    assert client.get("/health").json()["version"]=="0.2.0"
def test_agents():
    assert len(client.get("/agents").json())==5
def test_create_task():
    response=client.post("/tasks",json={"title":"Analisar repositório"})
    assert response.status_code==201
    task=response.json()
    assert task["status"]=="queued"
    assert client.get("/tasks/"+task["id"]).status_code==200
    assert any(item["id"]==task["id"] for item in client.get("/tasks").json())
def test_invalid_task():
    assert client.post("/tasks",json={"title":"x"}).status_code==422
def test_missing_task():
    assert client.get("/tasks/missing").status_code==404
def test_claim_and_finish():
    from services.api.storage import claim_task, finish_task, get_task
    response=client.post("/tasks",json={"title":"Validar worker"})
    task_id=response.json()["id"]
    claimed=claim_task()
    assert claimed is not None
    finish_task(claimed["id"],"completed",result="OK")
    assert get_task(claimed["id"])["result"]=="OK"
