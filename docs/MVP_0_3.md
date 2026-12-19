# PixelAgent Lab — MVP 0.3 (experimental)

## Entrega
- Cinco perfis de agentes especializados, com prompts distintos.
- Orquestração sequencial: Orion → Atlas → Nexus → Sentinel → Vector.
- Histórico de contributos partilhado com os agentes seguintes (limitado a 2500 caracteres por resposta anterior).
- Resultado final gravado como JSON no campo `result` da tarefa.
- Worker Ollama local continua opcional, sem execução de código nem operações no GitHub.

## Windows
```powershell
cd C:\Projects\LabAgents\PixelAgent-Lab
git fetch origin
git switch -c feature/mvp-0.3 --track origin/feature/mvp-0.3
.\.venv\Scripts\python.exe -m pip install -r services/api/requirements.txt pytest httpx
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn services.api.main:app --reload
```
Noutro terminal:
```powershell
cd C:\Projects\LabAgents\PixelAgent-Lab
.\.venv\Scripts\python.exe -m services.worker.worker
```
A UI pode ser servida com `.\.venv\Scripts\python.exe -m http.server 5173 --directory apps/web`.

## Atenção
Cada tarefa exige **cinco chamadas sequenciais** ao Ollama, o que pode demorar em computadores sem aceleração GPU. Uma falha interrompe a tarefa e grava `failed`. O pipeline ainda não recupera automaticamente tarefas interrompidas. A API local não tem autenticação: não a exponhas na internet. A integração ChatGPT, alojamento cloud e autorização de ações ficam para versões futuras.
