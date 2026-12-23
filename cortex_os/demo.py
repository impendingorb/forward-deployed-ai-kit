#!/usr/bin/env python3
"""End-to-end Cortex OS demo (fictional GlowSip data, $0, stdlib only).

Seeds all five memory types, spawns a crew, runs a resumable mission that
pauses at an approval gate, resumes after approval, and renders the
dashboard. Run: python3 -m cortex_os.demo  (or python3 cortex_os/demo.py)
"""
import json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from cortex_os.memory import MemoryStore
from cortex_os.mission import MissionExecutor
from cortex_os.swarm import SwarmFactory
from cortex_os.dashboard import render

ROOT=pathlib.Path(__file__).resolve().parents[1]

def main():
    mem=MemoryStore()
    mem.put("semantic","glowsip","Fictional demo brand GlowSip sells sparkling tea.",source="demo")
    mem.put("episodic","mission-1","Ran fictional lead follow-up mission; checker flagged one draft.")
    mem.put("procedural","approval","Always pause before customer-facing sends; human approves.")
    mem.put("working","current","Building Cortex OS demo dashboard.")
    mem.put("preference","identity","External identity is ImpendingOrb only.")
    print("memory stats:",mem.stats())
    print("search 'approval':",[r["key"] for r in mem.search("approval human")])

    factory=SwarmFactory()
    crew=factory.spawn_crew(["researcher","builder","checker","writer"])
    for agent,tool in zip(crew,["search","code","eval","draft"]):
        out,_=agent.run(f"fictional task for {agent.role}",tool,
                        lambda t:f"done: {t}")
        print(out)
    print("ledger:",factory.ledger())

    handlers={
      "research":lambda r,a:{"evidence":"fictional cited notes"},
      "draft":lambda r,a:{"draft":"Honest scoped draft. [human approval required]"},
      "send":lambda r,a:{"sent":False,"note":"demo: nothing actually sends"},
    }
    mission={"name":"fictional-glowsip-followup","steps":[
      {"id":"research","handler":"research"},
      {"id":"draft","handler":"draft"},
      {"id":"send","handler":"send","approval":True,"retries":1}]}
    ck=ROOT/"cortex_os"/".demo-checkpoint.json"
    if ck.exists(): ck.unlink()
    ex=MissionExecutor(ck,handlers); state=ex.start(mission)
    print("mission after start:",state["status"],"(paused at approval gate)")
    state=ex.approve("send")
    print("mission after approve:",state["status"],state["results"]["send"])

    stats={"memory_total":sum(mem.stats().values()),**{f"mem_{k}":v for k,v in mem.stats().items()},
           "agents":factory.ledger()["agents"],"runs":factory.ledger()["runs"],
           "total_cost_usd":0.0,"mission_status":state["status"],
           "trace_events":len(state["trace"])}
    out=render(stats,ROOT/"dashboard"/"index.html")
    print("dashboard:",out); print(json.dumps(stats,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
