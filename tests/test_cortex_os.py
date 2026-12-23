import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from cortex_os.memory import MemoryStore, MEMORY_TYPES
from cortex_os.mission import MissionExecutor
from cortex_os.swarm import SwarmFactory
from cortex_os.dashboard import render

def test_five_memory_types_crud_search():
    m=MemoryStore()
    for t in MEMORY_TYPES: m.put(t,f"k-{t}",f"{t} approval memory content")
    assert m.stats()=={t:1 for t in MEMORY_TYPES}
    assert m.get("semantic","k-semantic")["content"].startswith("semantic")
    m.put("semantic","k-semantic","updated fact")
    assert m.get("semantic","k-semantic")["content"]=="updated fact"
    assert m.search("approval")[0]["type"] in MEMORY_TYPES
    assert m.delete("working","k-working") and m.stats()["working"]==0
    try:
        m.put("bogus","x","y"); assert False
    except ValueError: pass

def test_mission_checkpoint_resume_approval_retry(tmp_path):
    calls={"n":0}
    def flaky(r,a):
        calls["n"]+=1
        if calls["n"]<2: raise RuntimeError("boom")
        return {"ok":True}
    handlers={"flaky":flaky,"send":lambda r,a:{"sent":False}}
    mission={"name":"t","steps":[{"id":"a","handler":"flaky","retries":2},
                                  {"id":"s","handler":"send","approval":True}]}
    ck=tmp_path/"ck.json"
    ex=MissionExecutor(ck,handlers); st=ex.start(mission)
    assert st["status"]=="paused_approval" and st["results"]["a"]["ok"]
    # fresh executor resumes from checkpoint file
    ex2=MissionExecutor(ck,handlers); st=ex2.approve("s")
    assert st["status"]=="complete" and st["attempts"]["a"]==2

def test_swarm_allowlist_and_ledger():
    f=SwarmFactory(); crew=f.spawn_crew(["researcher","writer"])
    out,_=crew[0].run("task","search",lambda t:"evidence")
    assert out=="evidence"
    try:
        crew[0].run("task","draft",lambda t:"x"); assert False
    except PermissionError: pass
    crew[1].run("task","draft",lambda t:"draft")
    led=f.ledger(); assert led["agents"]==2 and led["total_cost_usd"]==0.0
    assert led["approval_required_runs"]==1

def test_dashboard_renders(tmp_path):
    out=render({"agents":4,"total_cost_usd":0.0},tmp_path/"index.html")
    html=pathlib.Path(out).read_text()
    assert "Cortex OS Dashboard" in html and "ImpendingOrb" in html

def test_heldout_fixtures_exist_and_score():
    import json
    root=pathlib.Path(__file__).resolve().parents[1]
    fixtures=json.loads((root/"evals/heldout_fixtures.json").read_text())
    assert len(fixtures)>=10
    sys.path.insert(0,str(root/"evals"))
    from checker import check_draft
    score=sum(check_draft(f["text"])[0]==f["expected"] for f in fixtures)
    assert score>=8  # honest floor; exact score reported in HELDOUT.md
