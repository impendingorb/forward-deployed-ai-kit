"""Cortex OS memory: five typed memories in SQLite (stdlib only, $0).

Inspiration (patterns only, no code copied): mem0's memory-layer idea and
LangGraph checkpointing. This is an original, dependency-free implementation.

Types: episodic (what happened), semantic (facts), procedural (how-to),
working (current task scratchpad, TTL-friendly), preference (operator choices).
"""
import json, sqlite3, time, uuid

MEMORY_TYPES = ("episodic","semantic","procedural","working","preference")

class MemoryStore:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path); self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS memories(
            id TEXT PRIMARY KEY, type TEXT NOT NULL, key TEXT NOT NULL,
            content TEXT NOT NULL, tags TEXT DEFAULT '[]',
            confidence REAL DEFAULT 0.8, source TEXT DEFAULT '',
            created_at REAL, updated_at REAL, UNIQUE(type,key))""")
        self.db.commit()
    def put(self, mtype, key, content, tags=None, confidence=0.8, source=""):
        if mtype not in MEMORY_TYPES: raise ValueError(f"unknown memory type {mtype}")
        now=time.time(); row=self.get(mtype,key)
        mid=row["id"] if row else uuid.uuid4().hex[:12]
        self.db.execute("""INSERT INTO memories VALUES (?,?,?,?,?,?,?,?,?)
            ON CONFLICT(type,key) DO UPDATE SET content=excluded.content,
            tags=excluded.tags, confidence=excluded.confidence,
            source=excluded.source, updated_at=excluded.updated_at""",
            (mid,mtype,key,content,json.dumps(tags or []),confidence,source,
             row["created_at"] if row else now, now)); self.db.commit()
        return self.get(mtype,key)
    def get(self,mtype,key):
        r=self.db.execute("SELECT * FROM memories WHERE type=? AND key=?",(mtype,key)).fetchone()
        return dict(r) if r else None
    def delete(self,mtype,key):
        cur=self.db.execute("DELETE FROM memories WHERE type=? AND key=?",(mtype,key))
        self.db.commit(); return cur.rowcount>0
    def list(self,mtype=None,limit=100):
        q="SELECT * FROM memories"+(" WHERE type=?" if mtype else "")+" ORDER BY updated_at DESC LIMIT ?"
        args=(mtype,limit) if mtype else (limit,)
        return [dict(r) for r in self.db.execute(q,args)]
    def search(self,query,mtype=None,limit=10):
        """Keyword search ranked by term overlap x confidence (TF-IDF-lite)."""
        terms=[t.lower() for t in query.split() if len(t)>2]
        scored=[]
        for r in self.list(mtype,limit=1000):
            hay=(r["key"]+" "+r["content"]+" "+r["tags"]).lower()
            hits=sum(hay.count(t) for t in terms)
            if hits: scored.append((hits*r["confidence"],r))
        return [r for _,r in sorted(scored,key=lambda x:-x[0])[:limit]]
    def stats(self):
        return {t:self.db.execute("SELECT COUNT(*) FROM memories WHERE type=?",(t,)).fetchone()[0]
                for t in MEMORY_TYPES}
    def prune_working(self,older_than_seconds=3600):
        cur=self.db.execute("DELETE FROM memories WHERE type='working' AND updated_at<?",
                            (time.time()-older_than_seconds,)); self.db.commit()
        return cur.rowcount
