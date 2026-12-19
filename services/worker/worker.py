"""Local text-only multi-agent worker; no code execution or network exposure."""
import json
import os
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from services.api.storage import claim_task, finish_task
from services.worker.agents import run_pipeline

OLLAMA_URL = os.getenv("PIXELAGENT_OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.getenv("PIXELAGENT_OLLAMA_MODEL", "qwen2.5:3b")
POLL_SECONDS = max(1, int(os.getenv("PIXELAGENT_POLL_SECONDS", "5")))

def ask_ollama(agent_id, prompt):
    payload = json.dumps({"model": MODEL, "prompt": prompt, "stream": False}).encode("utf-8")
    request = Request(OLLAMA_URL.rstrip("/") + "/api/generate", data=payload,
                      headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=180) as response:
        result = json.load(response)
    answer = result.get("response", "").strip()
    if not answer:
        raise RuntimeError(f"Ollama returned an empty response for {agent_id}")
    return answer

def run_once():
    task = claim_task(agent_id="orion")
    if task is None:
        return False
    try:
        history = run_pipeline(task, ask_ollama)
        finish_task(task["id"], "completed", result=json.dumps(history, ensure_ascii=False))
    except Exception as exc:
        finish_task(task["id"], "failed", error=f"{type(exc).__name__}: {exc}")
    return True

if __name__ == "__main__":
    print(f"PixelAgent multi-agent worker started. Model={MODEL}. Ctrl+C to stop.")
    try:
        while True:
            if not run_once():
                time.sleep(POLL_SECONDS)
    except KeyboardInterrupt:
        print("Worker stopped.")
