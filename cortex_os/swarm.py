"""Swarm factory: spawn role agents from templates, with trace + cost ledger.

Pattern inspiration: CrewAI role-based crews and AutoGen/AG2 multi-agent
conversations (reference only; original stdlib implementation). Agents here
are deterministic local workers ($0): each template declares role, goal,
tools it may use, and an approval requirement. The factory enforces tool
allowlists and records every spawn/run in a trace with a cost ledger.
"""
import time, uuid

TEMPLATES={
 "researcher":{"goal":"gather cited public evidence","tools":["search","ingest"],"approval":False},
 "builder":{"goal":"build the smallest working artifact","tools":["code","test"],"approval":False},
 "checker":{"goal":"blind-audit claims, scope, licenses","tools":["eval","search"],"approval":False},
 "writer":{"goal":"draft customer-facing copy","tools":["draft"],"approval":True},
 "operator":{"goal":"approve external actions","tools":["approve"],"approval":True},
}
class Agent:
    def __init__(self,role,name=None):
        if role not in TEMPLATES: raise ValueError(f"unknown role {role}")
        self.id=uuid.uuid4().hex[:8]; self.role=role
        self.name=name or f"{role}-{self.id}"
        self.template=TEMPLATES[role]; self.runs=[]
    def run(self,task,tool,fn):
        if tool not in self.template["tools"]:
            raise PermissionError(f"{self.role} may not use tool {tool}")
        t0=time.time(); out=fn(task)
        rec={"agent":self.name,"role":self.role,"task":task,"tool":tool,
             "seconds":round(time.time()-t0,4),"cost_usd":0.0,
             "needs_approval":self.template["approval"]}
        self.runs.append(rec); return out,rec

class SwarmFactory:
    def __init__(self): self.agents=[]; self.trace=[]
    def spawn(self,role,name=None):
        a=Agent(role,name); self.agents.append(a)
        self.trace.append({"event":"spawn","agent":a.name,"role":role})
        return a
    def spawn_crew(self,roles):
        return [self.spawn(r) for r in roles]
    def ledger(self):
        runs=[r for a in self.agents for r in a.runs]
        return {"agents":len(self.agents),"runs":len(runs),
                "total_cost_usd":round(sum(r["cost_usd"] for r in runs),4),
                "approval_required_runs":sum(r["needs_approval"] for r in runs)}
