from services.worker.agents import AGENTS, PIPELINE, build_prompt, run_pipeline

def test_all_agents_registered():
    assert len(AGENTS)==5
    assert len(set(PIPELINE))==5

def test_pipeline_handoffs():
    calls=[]
    def fake_generate(agent_id,prompt):
        calls.append((agent_id,prompt))
        return f"Parecer de {agent_id}"
    results=run_pipeline({"title":"Criar API","description":"MVP de testes"},fake_generate)
    assert [r["agent_id"] for r in results]==list(PIPELINE)
    assert "Parecer de orion" in calls[1][1]
    assert len(results)==5

def test_reject_empty_result():
    try:
        run_pipeline({"title":"Teste","description":""},lambda *_:"")
        assert False
    except ValueError:
        pass

def test_prompt_restricts_actions():
    prompt=build_prompt("sentinel","Auditar","Código")
    assert "não editas ficheiros" in prompt
