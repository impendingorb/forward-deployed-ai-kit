"""Resumable mission executor: checkpoints, retry, approval gates.

Pattern inspiration: LangGraph-style stateful graphs + human-in-the-loop
interrupts (reference only; original stdlib implementation).
A mission is an ordered list of steps. State is checkpointed to JSON after
every step, so a crashed/paused mission resumes exactly where it stopped.
Steps marked approval=True pause until approve() is called. Nothing here
sends, posts, or spends: approval gates are the point.
"""
import json, pathlib, time, traceback

class MissionExecutor:
    def __init__(self, checkpoint_path, handlers):
        self.path=pathlib.Path(checkpoint_path); self.handlers=handlers
        self.state=self._load()
    def _load(self):
        if self.path.exists(): return json.loads(self.path.read_text())
        return {"mission":None,"status":"idle","step_index":0,"results":{},
                "attempts":{},"trace":[],"approved":[]}
    def _save(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.path.write_text(json.dumps(self.state,indent=2))
    def _trace(self,event,**kw):
        self.state["trace"].append({"t":round(time.time(),3),"event":event,**kw})
    def start(self,mission):
        self.state={"mission":mission,"status":"running","step_index":0,
                    "results":{},"attempts":{},"trace":[],"approved":[]}
        self._trace("mission_start",name=mission["name"]); self._save()
        return self.run()
    def approve(self,step_id):
        if step_id not in self.state["approved"]:
            self.state["approved"].append(step_id)
        self._trace("approved",step=step_id); self._save(); return self.run()
    def resume(self):
        if self.state["status"] in ("paused_approval","failed","running"):
            self.state["status"]="running"; return self.run()
        return self.state
    def run(self):
        steps=self.state["mission"]["steps"]
        while self.state["step_index"] < len(steps):
            step=steps[self.state["step_index"]]; sid=step["id"]
            if step.get("approval") and sid not in self.state["approved"]:
                self.state["status"]="paused_approval"
                self._trace("paused_approval",step=sid); self._save()
                return self.state
            handler=self.handlers[step["handler"]]
            max_retries=step.get("retries",2); attempt=0
            while True:
                attempt+=1; self.state["attempts"][sid]=attempt
                try:
                    out=handler(self.state["results"], step.get("args",{}))
                    self.state["results"][sid]=out
                    self._trace("step_ok",step=sid,attempt=attempt); break
                except Exception as e:  # retry with trace, then fail resumable
                    self._trace("step_error",step=sid,attempt=attempt,error=str(e))
                    if attempt>max_retries:
                        self.state["status"]="failed"; self._save()
                        return self.state
            self.state["step_index"]+=1; self._save()  # checkpoint per step
        self.state["status"]="complete"; self._trace("mission_complete")
        self._save(); return self.state
