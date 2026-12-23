#!/usr/bin/env python3
"""Cortex compile/RSI pipeline ($0, stdlib-first).
ingest public URL/text/file -> Markdown -> chunk -> JSONL store
search: local TF-IDF cosine (stdlib); optional Qdrant if server reachable.
"""
import argparse, hashlib, html.parser, json, math, pathlib, re, sys, time, urllib.request, collections

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "data"
CHUNKS = DATA / "chunks.jsonl"
SOURCES = DATA / "sources.jsonl"

class TextExtractor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=False; self.title=""; self._t=False
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","noscript"): self.skip=True
        if tag=="title": self._t=True
        if tag in ("p","br","li","h1","h2","h3","h4","div"): self.parts.append("\n")
        if tag in ("h1","h2","h3"): self.parts.append("#"*(int(tag[1]))+" ")
    def handle_endtag(self,tag):
        if tag in ("script","style","noscript"): self.skip=False
        if tag=="title": self._t=False
    def handle_data(self,d):
        if self.skip: return
        if self._t: self.title+=d.strip()
        if d.strip(): self.parts.append(d.strip()+" ")

def html_to_md(html_text):
    try:
        from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
        md = DefaultMarkdownGenerator().generate_markdown(html_text).raw_markdown
        if md and len(md.strip())>20:
            return md, "crawl4ai-markdown-generator"
    except Exception:
        pass
    p=TextExtractor(); p.feed(html_text)
    md=re.sub(r"\n{3,}","\n\n","".join(p.parts)).strip()
    return (f"# {p.title}\n\n"+md if p.title else md), "stdlib-html-parser"

def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"CortexPipeline/1.0 (+public ingest)"})
    with urllib.request.urlopen(req,timeout=30) as r:
        raw=r.read(); ctype=r.headers.get_content_type()
    text=raw.decode("utf-8","replace")
    if "html" in ctype or text.lstrip().lower().startswith(("<!doctype","<html")):
        md,engine=html_to_md(text); return md,engine
    return text,"raw-text"

def chunk_text(text,size=800,overlap=120):
    paras=[p.strip() for p in re.split(r"\n\s*\n",text) if p.strip()]
    chunks=[]; cur=""
    for p in paras:
        if len(cur)+len(p)+2<=size:
            cur=(cur+"\n\n"+p).strip()
        else:
            if cur: chunks.append(cur)
            if len(p)>size:
                for i in range(0,len(p),size-overlap): chunks.append(p[i:i+size])
                cur=""
            else: cur=p
    if cur: chunks.append(cur)
    return chunks or ([text[:size]] if text.strip() else [])

def load_jsonl(path):
    if not path.exists(): return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]

def qdrant_status():
    try:
        import urllib.request as u
        with u.urlopen("http://localhost:6333/healthz",timeout=2) as r:
            return f"available ({r.status})"
    except Exception as e:
        return f"unavailable ({type(e).__name__}); using local TF-IDF"

def ingest(source, kind):
    if kind=="url":
        md,engine=fetch(source); title=source
    elif kind=="file":
        p=pathlib.Path(source).expanduser(); md=p.read_text(errors="replace"); engine="file"; title=p.name
    else:
        md=source; engine="raw-text"; title="inline-text"
    DATA.mkdir(parents=True,exist_ok=True)
    sid=hashlib.sha256((source+md[:200]).encode()).hexdigest()[:12]
    existing={c["id"] for c in load_jsonl(CHUNKS)}
    chunks=chunk_text(md); added=0
    with CHUNKS.open("a") as f:
        for i,ch in enumerate(chunks):
            cid=f"{sid}-{i}"
            if cid in existing: continue
            f.write(json.dumps({"id":cid,"source":source,"title":title,"idx":i,"text":ch,
                "chars":len(ch),"engine":engine,"ts":int(time.time())})+"\n"); added+=1
    with SOURCES.open("a") as f:
        f.write(json.dumps({"id":sid,"source":source,"kind":kind,"engine":engine,
            "chars":len(md),"chunks":len(chunks),"added":added,"ts":int(time.time())})+"\n")
    # save compiled markdown
    out=DATA/f"{sid}.md"; out.write_text(md)
    print(f"ingested {source} via {engine}: {len(md)} chars, {len(chunks)} chunks ({added} new) -> {out}")
    return sid

STOP=set("the a an and or of to in is are for on with as by at from this that it be".split())
def tokens(s): return [t for t in re.findall(r"[a-z0-9]+",s.lower()) if t not in STOP and len(t)>1]

def search(query,top=5):
    chunks=load_jsonl(CHUNKS)
    if not chunks: print("no chunks; ingest first"); return
    docs=[tokens(c["text"]) for c in chunks]
    df=collections.Counter()
    for d in docs:
        for t in set(d): df[t]+=1
    N=len(docs)
    def vec(toks):
        tf=collections.Counter(toks); v={}
        for t,c in tf.items():
            v[t]=(1+math.log(c))*math.log((N+1)/(df.get(t,0)+1)+1)
        n=math.sqrt(sum(x*x for x in v.values())) or 1
        return {t:x/n for t,x in v.items()}
    qv=vec(tokens(query)); scored=[]
    for c,d in zip(chunks,docs):
        dv=vec(d); score=sum(qv.get(t,0)*dv.get(t,0) for t in qv)
        if score>0: scored.append((score,c))
    scored.sort(key=lambda x:-x[0])
    print(f"query: {query} | chunks searched: {N} | qdrant: {qdrant_status()}")
    for score,c in scored[:top]:
        print(f"\n[{score:.3f}] {c['title']} ({c['source']}) chunk {c['idx']}")
        print(c["text"][:400].replace("\n"," "))

def stats():
    chunks=load_jsonl(CHUNKS); sources=load_jsonl(SOURCES)
    print(f"sources ingested: {len(sources)}")
    print(f"chunks stored: {len(chunks)}")
    print(f"total chunk chars: {sum(c['chars'] for c in chunks)}")
    print(f"unique sources in chunks: {len({c['source'] for c in chunks})}")
    print(f"store: {CHUNKS}")
    print(f"qdrant: {qdrant_status()}")
    print("search engine: local TF-IDF cosine (stdlib; sklearn not required)")

def main():
    p=argparse.ArgumentParser(prog="cortex_pipeline")
    sub=p.add_subparsers(dest="cmd",required=True)
    i=sub.add_parser("ingest"); i.add_argument("source"); i.add_argument("--kind",choices=["url","file","text"],default=None)
    s=sub.add_parser("search"); s.add_argument("query"); s.add_argument("--top",type=int,default=5)
    sub.add_parser("stats")
    a=p.parse_args()
    if a.cmd=="ingest":
        kind=a.kind or ("url" if a.source.startswith(("http://","https://")) else "file" if pathlib.Path(a.source).expanduser().exists() else "text")
        ingest(a.source,kind)
    elif a.cmd=="search": search(a.query,a.top)
    else: stats()

if __name__=="__main__": main()
