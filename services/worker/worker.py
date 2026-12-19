"""Opt-in worker: processes queued tasks using local Ollama only.

No code execution, filesystem tools, GitHub writes or cloud fallback.
"""
import json
import os
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from services.api.storage import claim_task, finish_task

OLLAMA_URL = os.getenv("PIXELAGENT_OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.getenv("PIXELAGENT_OLLAMA_MODEL", "qwen2.5:3b")
POLL_SECONDS = max(1, int(os.getenv("PIXELAGENT_POLL_SECONDS", "5")))

def ask_ollama(task):
    prompt = ("És Nexus, assistente de engenharia de software. Responde em português. "
              "Produz apenas análise e recomendações textuais; não afirmes ter alterado ficheiros.\n\n"
              f"Tarefa: {task['title']}\nDescrição: {task['description']}")
    payload = json.dumps({"model": MODEL, "prompt": prompt, "stream": False}).encode("utf-8")
    request = Request(OLLAMA_URL.rstrip("/") + "/api/generate", data=payload,
                      headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=180) as response:
        result = json.load(response)
    answer = result.get("response", "").strip()
    if not answer:
        raise RuntimeError("Ollama returned an empty response")
    return answer

def run_once():
    task = claim_task()
    if task is None:
        return False
    try:
        finish_task(task["id"], "completed", result=ask_ollama(task))
    except Exception as exc:
        finish_task(task["id"], "failed", error=f"{type(exc).__name__}: {exc}")
    return True

if __name__ == "__main__":
    print(f"PixelAgent worker started. Ollama model={MODEL}. Ctrl+C to stop.")
    try:
        while True:
            if not run_once():
                time.sleep(POLL_SECONDS)
    except KeyboardInterrupt:
        print("Worker stopped.")
