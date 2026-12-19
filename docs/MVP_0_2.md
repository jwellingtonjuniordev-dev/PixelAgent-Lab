# MVP 0.2 — Persistência e worker Ollama local (experimental)

## Windows PowerShell
Na raiz `C:\Projects\LabAgents\PixelAgent-Lab`:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r services/api/requirements.txt
.\.venv\Scripts\python.exe -m pip install pytest httpx
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn services.api.main:app --reload
```

O erro `uvicorn não é reconhecido` ocorre quando o executável não está instalado no ambiente ativo ou não está no PATH. Invocar `python -m uvicorn` através da venv resolve sem alterar o PATH.

Noutro terminal:
```powershell
.\.venv\Scripts\python.exe -m services.worker.worker
```
Antes, instalar e iniciar o Ollama e descarregar o modelo: `ollama pull qwen2.5:3b`.

## Limites e segurança
- SQLite persiste tarefas em `data/pixelagent.sqlite3`, que não deve ir para Git.
- Worker é **opt-in** e funciona apenas enquanto estiver ligado.
- Só o agente Nexus processa tarefas; os outros são representações visuais.
- Resultados são apenas texto; **não executa código nem modifica repositórios**.
- Não existe fallback automático para APIs pagas, integração MCP ou hospedagem 24/7.
- Não expor API sem autenticação à internet.
- A fila suporta um worker de cada vez em operação normal; recuperação de tarefas interrompidas ainda não está implementada.
