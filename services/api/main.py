from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from services.api import storage

app = FastAPI(title="PixelAgent Lab", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_methods=["GET","POST"], allow_headers=["*"])
AGENTS = [
    {"id":"orion","name":"Orion","role":"Gestor","color":"#f0bb58"},
    {"id":"atlas","name":"Atlas","role":"Arquiteto","color":"#74b9ff"},
    {"id":"nexus","name":"Nexus","role":"Programador","color":"#75d9a1"},
    {"id":"sentinel","name":"Sentinel","role":"Segurança","color":"#e899a7"},
    {"id":"vector","name":"Vector","role":"Tester","color":"#b8a0f4"},
]
class Status(str, Enum):
    queued="queued"
    running="running"
    completed="completed"
    failed="failed"
class TaskIn(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="", max_length=2000)
class Task(BaseModel):
    id: str
    title: str
    description: str
    status: Status
    created_at: datetime
    result: str | None = None
    error: str | None = None
    agent_id: str | None = None
@app.get("/health")
def health(): return {"status":"ok","version":"0.2.0","mode":"local-experimental"}
@app.get("/agents")
def agents(): return [{**agent,"status":"available" if agent["id"]=="nexus" else "demo"} for agent in AGENTS]
@app.get("/tasks", response_model=list[Task])
def list_tasks(): return storage.list_tasks()
@app.post("/tasks", response_model=Task, status_code=201)
def create_task(payload:TaskIn):
    task=Task(id=str(uuid4()),title=payload.title,description=payload.description,status=Status.queued,created_at=datetime.now(timezone.utc))
    storage.insert_task(task.model_dump(mode="json"))
    return task
@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id:str):
    task=storage.get_task(task_id)
    if task is None: raise HTTPException(404,"Task not found")
    return task
