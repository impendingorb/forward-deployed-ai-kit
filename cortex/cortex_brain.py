#!/usr/bin/env python3
"""Cortex BRAIN auto-scrape framework MVP ($0).

Approved-source registry -> ingest adapters (existing toolbox) -> hash dedupe
-> distill template -> index via cortex-pipeline TF-IDF -> cross-reference
search -> bot routing.

Guardrails (hard-coded, not optional):
- A source can only be added with --approved (operator-approved flag).
- Only public, legitimate sources: no login bypass, no paywall bypass,
  no credential use, no rate-limit evasion. Fetch uses a plain UA, one
  request per ingest, robots/ToS are the operator's responsibility to check
  before approving a source.
- Scheduler ships DISABLED (design only) until the operator approves enabling it.
- Nothing is published, posted, or sent anywhere by this tool.

Optional Crawl4AI/Docling/yt-dlp adapters activate if those packages are installed.
Stdlib-only fallback works for URL/file/text ingest + search + route.
"""
import argparse, hashlib, json, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))  # sibling modules work as script or package
REGISTRY = ROOT / "registry.json"
ROUTING = ROOT / "routing_rules.json"
DATA = ROOT / "data"
STATE = DATA / "state.json"          # source_id -> {content_hash, last_ingest_ts, ...}
LOG = DATA / "ingest_log.jsonl"
DISTILL_DIR = ROOT / "distill"
PIPELINE_DIR = ROOT  # pipeline CLI ships alongside this file

BOTS = ["Scout", "Builder", "Fixer", "HookLab", "Seller", "GitHub", "Cortex"]

# ---------------------------------------------------------------- registry
def load_registry():
    if REGISTRY.exists():
        return json.loads(REGISTRY.read_text())
    return {"version": 1, "policy": {
        "approved_only": True,
        "public_legitimate_only": True,
        "no_login_or_paywall_bypass": True,
        "scheduler_enabled": False,
        "note": "Sources enter only with the operator's explicit approval (--approved). "
                "Scheduler design in scheduler/ ships disabled."},
        "sources": []}

def save_registry(reg):
    REGISTRY.write_text(json.dumps(reg, indent=2) + "\n")

def source_id(locator):
    return hashlib.sha256(locator.encode()).hexdigest()[:12]

def infer_type(locator):
    if re.search(r"(youtube\.com|youtu\.be)/", locator):
        return "youtube"
    if locator.startswith(("http://", "https://")):
        return "url"
    p = pathlib.Path(locator).expanduser()
    if p.suffix.lower() in (".pdf", ".docx", ".pptx", ".xlsx", ".html", ".htm"):
        return "document"
    if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".mov", ".webm"):
        return "audio"
    return "file"

def cmd_add_source(a):
    if not a.approved:
        print("REFUSED: add-source requires --approved (operator-approved flag). "
              "No source enters the registry without it.", file=sys.stderr)
        return 2
    reg = load_registry()
    sid = source_id(a.locator)
    if any(s["id"] == sid for s in reg["sources"]):
        print(f"already registered: {sid} {a.locator}")
        return 0
    bots = [b.strip() for b in a.bots.split(",") if b.strip()] if a.bots else []
    bad = [b for b in bots if b not in BOTS]
    if bad:
        print(f"REFUSED: unknown bot(s) {bad}; valid: {BOTS}", file=sys.stderr)
        return 2
    entry = {
        "id": sid,
        "locator": a.locator,
        "type": a.type or infer_type(a.locator),
        "approved": True,
        "approved_by": a.approved_by,
        "approved_ts": int(time.time()),
        "public_legitimate": True,
        "tags": [t.strip() for t in a.tags.split(",") if t.strip()] if a.tags else [],
        "bots": bots,
        "cadence": a.cadence,          # design only; scheduler disabled
        "status": "active",
        "notes": a.notes or "",
    }
    reg["sources"].append(entry)
    save_registry(reg)
    print(f"added approved source {sid} [{entry['type']}] {a.locator} "
          f"tags={entry['tags']} bots={bots} cadence={a.cadence}")
    return 0

def cmd_list_sources(a):
    reg = load_registry()
    print(f"policy: approved_only={reg['policy']['approved_only']} "
          f"scheduler_enabled={reg['policy']['scheduler_enabled']}")
    for s in reg["sources"]:
        print(f"{s['id']} [{s['type']}] approved={s['approved']} "
              f"cadence={s['cadence']} tags={s['tags']} bots={s['bots']} {s['locator']}")
    print(f"total: {len(reg['sources'])}")
    return 0

# ---------------------------------------------------------------- adapters
def adapter_url(url):
    """URL fetch -> Markdown via cortex-pipeline (Crawl4AI generator, stdlib fallback)."""
    sys.path.insert(0, str(PIPELINE_DIR))
    import cortex_pipeline as cp
    md, engine = cp.fetch(url)
    return md, f"url:{engine}"

def adapter_file(path):
    p = pathlib.Path(path).expanduser()
    return p.read_text(errors="replace"), "file"

def adapter_document(path):
    """PDF/Office/HTML via Docling if importable; else honest note + text fallback."""
    try:
        from docling.document_converter import DocumentConverter
        result = DocumentConverter().convert(str(pathlib.Path(path).expanduser()))
        return result.document.export_to_markdown(), "docling"
    except Exception as e:
        p = pathlib.Path(path).expanduser()
        if p.suffix.lower() in (".html", ".htm"):
            sys.path.insert(0, str(PIPELINE_DIR))
            import cortex_pipeline as cp
            md, engine = cp.html_to_md(p.read_text(errors="replace"))
            return md, f"document-fallback:{engine} (docling unavailable: {type(e).__name__})"
        return (f"# {p.name}\n\n[Docling unavailable ({type(e).__name__}: {e}). "
                f"Install docling to enable "
                f"PDF/Office/OCR conversion. No content extracted.]\n",
                "document-note-only")

def adapter_youtube(url):
    """yt-dlp metadata + subtitles if available; transcript note otherwise.
    Only for videos ImpendingOrb approved; respects platform ToS/availability."""
    ytdlp = ROOT.parent / ".venv" / "bin" / "yt-dlp"
    cmd = [str(ytdlp)] if ytdlp.exists() else ["yt-dlp"]
    try:
        out = subprocess.run(cmd + ["--dump-single-json", "--no-warnings",
                                    "--skip-download", url],
                             capture_output=True, text=True, timeout=60)
        if out.returncode != 0:
            raise RuntimeError(out.stderr.strip()[:300] or "yt-dlp failed")
        meta = json.loads(out.stdout)
        lines = [f"# {meta.get('title','(untitled)')}", "",
                 f"- channel: {meta.get('channel') or meta.get('uploader')}",
                 f"- upload_date: {meta.get('upload_date')}",
                 f"- duration_s: {meta.get('duration')}",
                 f"- view_count: {meta.get('view_count')}",
                 f"- url: {url}", "", "## Description", "",
                 (meta.get("description") or "")[:4000], "",
                 "## Transcript", "",
                 "[Not fetched in MVP. Next step: yt-dlp --write-auto-subs "
                 "--sub-format vtt --skip-download, then clean VTT to text; "
                 "if no captions, faster-whisper on audio ImpendingOrb owns/"
                 "is licensed to use.]"]
        return "\n".join(lines), "yt-dlp-metadata"
    except Exception as e:
        return (f"# YouTube source\n\n- url: {url}\n\n"
                f"[yt-dlp metadata unavailable: {type(e).__name__}: {e}. "
                f"Transcript path: captions via yt-dlp, else faster-whisper "
                f"on licensed audio.]\n", "youtube-note-only")

def adapter_audio(path):
    return (f"# Audio source: {pathlib.Path(path).expanduser().name}\n\n"
            "[Transcription not run in MVP. Path: faster-whisper (installed, "
            "CPU int8, model downloads on first use) via toolbox venv:\n"
            "  from faster_whisper import WhisperModel\n"
            "  WhisperModel('small', device='cpu', compute_type='int8')"
            ".transcribe(path)\n"
            "Only transcribe audio ImpendingOrb owns or is licensed to use.]\n",
            "whisper-note-only")

ADAPTERS = {"url": adapter_url, "file": adapter_file, "document": adapter_document,
            "youtube": adapter_youtube, "audio": adapter_audio}

# ---------------------------------------------------------------- distill
def distill_template(entry, md, engine, content_hash):
    headings = re.findall(r"^#{1,3}\s+.+", md, flags=re.M)[:10]
    first = " ".join(md.split()[:60])
    bots = entry["bots"] or route_text(md)[0]
    return f"""# Distill: {entry['locator']}

- source_id: {entry['id']}
- type: {entry['type']} | adapter: {engine}
- content_hash: {content_hash}
- ingested_ts: {int(time.time())}
- tags: {', '.join(entry['tags']) or '(none)'}
- routed_bots: {', '.join(bots)}

## Auto-extract (verify before trusting)
- headings: {'; '.join(h.strip('# ') for h in headings) or '(none found)'}
- opening: {first}...

## Claim
<!-- One sentence: what does this source assert/teach? -->

## Evidence
<!-- Cited specifics: numbers, quotes (short), links, dates. Mark self/vendor-reported. -->

## Confidence
<!-- high / medium / low + why (primary source? dated? corroborated?) -->

## Behavior change
<!-- What should the team DO differently because of this? 'None yet' is valid. -->

## Bot routing
<!-- Which bot owns acting on this, and what is their next concrete step? -->
- owner: {bots[0] if bots else 'Cortex'}
- next_step:
"""

# ---------------------------------------------------------------- routing
def load_routing():
    if ROUTING.exists():
        return json.loads(ROUTING.read_text())
    return {"rules": [], "default": ["Cortex"]}

def route_text(text):
    rules = load_routing()
    low = text.lower()
    hits = []
    for r in rules.get("rules", []):
        matched = [k for k in r["keywords"] if k.lower() in low]
        if matched:
            hits.append((r["bot"], matched, r.get("action", "")))
    bots = [h[0] for h in hits] or rules.get("default", ["Cortex"])
    return bots, hits

def cmd_route(a):
    bots, hits = route_text(a.text)
    print(f"route -> {', '.join(bots)}")
    for bot, matched, action in hits:
        print(f"  {bot}: matched {matched} :: {action}")
    if not hits:
        print("  (no keyword rule matched; default Cortex holds it for distill)")
    return 0

# ---------------------------------------------------------------- ingest
def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}

def cmd_ingest(a):
    reg = load_registry()
    if a.all_approved:
        targets = [s for s in reg["sources"] if s["approved"] and s["status"] == "active"]
    elif a.source_id:
        targets = [s for s in reg["sources"] if s["id"] == a.source_id]
        if not targets:
            print(f"unknown source_id {a.source_id}", file=sys.stderr); return 2
    else:
        print("specify --source-id or --all-approved", file=sys.stderr); return 2

    DATA.mkdir(parents=True, exist_ok=True)
    DISTILL_DIR.mkdir(parents=True, exist_ok=True)
    state = load_state()
    sys.path.insert(0, str(PIPELINE_DIR))
    import cortex_pipeline as cp

    for entry in targets:
        if not entry["approved"]:
            print(f"SKIP unapproved {entry['id']} {entry['locator']}"); continue
        try:
            md, engine = ADAPTERS[entry["type"]](entry["locator"])
        except Exception as e:
            print(f"FAIL {entry['id']} {entry['locator']}: {type(e).__name__}: {e}")
            continue
        content_hash = hashlib.sha256(md.encode()).hexdigest()
        prev = state.get(entry["id"], {})
        if prev.get("content_hash") == content_hash and not a.force:
            print(f"DEDUPED {entry['id']} {entry['locator']} hash unchanged "
                  f"({content_hash[:12]}); skipped re-index")
            continue
        # Index the Markdown we already fetched into the cortex-pipeline
        # TF-IDF store (no re-fetch; locator kept for search provenance).
        sid = index_markdown(cp, entry, md, engine)
        distill_path = DISTILL_DIR / f"{entry['id']}.md"
        distill_path.write_text(distill_template(entry, md, engine, content_hash))
        state[entry["id"]] = {"content_hash": content_hash, "engine": engine,
                              "chars": len(md), "pipeline_source_id": sid,
                              "last_ingest_ts": int(time.time())}
        with LOG.open("a") as f:
            f.write(json.dumps({"source_id": entry["id"], "locator": entry["locator"],
                                "engine": engine, "chars": len(md),
                                "content_hash": content_hash,
                                "ts": int(time.time())}) + "\n")
        print(f"INGESTED {entry['id']} [{entry['type']}] via {engine}: "
              f"{len(md)} chars -> pipeline {sid}, distill {distill_path.name}")
    STATE.write_text(json.dumps(state, indent=2) + "\n")
    return 0

def index_markdown(cp, entry, md, engine):
    """Chunk + append to cortex-pipeline store without re-fetching."""
    cp.DATA.mkdir(parents=True, exist_ok=True)
    sid = hashlib.sha256((entry["locator"] + md[:200]).encode()).hexdigest()[:12]
    existing = {c["id"] for c in cp.load_jsonl(cp.CHUNKS)}
    chunks = cp.chunk_text(md); added = 0
    with cp.CHUNKS.open("a") as f:
        for i, ch in enumerate(chunks):
            cid = f"{sid}-{i}"
            if cid in existing:
                continue
            f.write(json.dumps({"id": cid, "source": entry["locator"],
                                "title": entry["locator"], "idx": i, "text": ch,
                                "chars": len(ch), "engine": f"cortex-brain:{engine}",
                                "ts": int(time.time())}) + "\n")
            added += 1
    with cp.SOURCES.open("a") as f:
        f.write(json.dumps({"id": sid, "source": entry["locator"], "kind": entry["type"],
                            "engine": f"cortex-brain:{engine}", "chars": len(md),
                            "chunks": len(chunks), "added": added,
                            "ts": int(time.time())}) + "\n")
    (cp.DATA / f"{sid}.md").write_text(md)
    print(f"  indexed: {len(chunks)} chunks ({added} new) in cortex-pipeline store")
    return sid

def cmd_api(a):
    """No-signup free APIs (free_apis.py): query tool by default;
    --ingest indexes into Cortex memory and REQUIRES --approved."""
    import free_apis
    if a.ingest and not a.approved:
        print("REFUSED: api --ingest requires --approved (ImpendingOrb-approved "
              "flag). Query without --ingest is always allowed.", file=sys.stderr)
        return 2
    try:
        md, engine, meta = free_apis.fetch_api(a.name, a.query, a.limit)
    except Exception as e:
        print(f"FAIL api {a.name} {a.query!r}: {type(e).__name__}: {e}",
              file=sys.stderr)
        return 1
    print(md)
    print(f"[engine={engine} meta={meta}]", file=sys.stderr)
    if not a.ingest:
        bots, _ = route_text(md)
        print(f"[query only, not ingested; routing hint -> {', '.join(bots)}]",
              file=sys.stderr)
        return 0
    # Approved ingest: same dedupe -> distill -> index -> route path as sources.
    DATA.mkdir(parents=True, exist_ok=True)
    DISTILL_DIR.mkdir(parents=True, exist_ok=True)
    locator = f"api:{a.name}:{a.query}"
    entry = {"id": source_id(locator), "locator": locator, "type": "api",
             "approved": True,
             "tags": [t.strip() for t in a.tags.split(",") if t.strip()] if a.tags else [a.name],
             "bots": [b.strip() for b in a.bots.split(",") if b.strip()] if a.bots else []}
    bad = [b for b in entry["bots"] if b not in BOTS]
    if bad:
        print(f"REFUSED: unknown bot(s) {bad}; valid: {BOTS}", file=sys.stderr)
        return 2
    content_hash = hashlib.sha256(md.encode()).hexdigest()
    state = load_state()
    if state.get(entry["id"], {}).get("content_hash") == content_hash and not a.force:
        print(f"DEDUPED {entry['id']} {locator} hash unchanged; skipped re-index",
              file=sys.stderr)
        return 0
    sys.path.insert(0, str(PIPELINE_DIR))
    import cortex_pipeline as cp
    sid = index_markdown(cp, entry, md, engine)
    distill_path = DISTILL_DIR / f"{entry['id']}.md"
    distill_path.write_text(distill_template(entry, md, engine, content_hash))
    state[entry["id"]] = {"content_hash": content_hash, "engine": engine,
                          "chars": len(md), "pipeline_source_id": sid,
                          "last_ingest_ts": int(time.time())}
    STATE.write_text(json.dumps(state, indent=2) + "\n")
    with LOG.open("a") as f:
        f.write(json.dumps({"source_id": entry["id"], "locator": locator,
                            "engine": engine, "chars": len(md),
                            "content_hash": content_hash,
                            "ts": int(time.time())}) + "\n")
    bots = entry["bots"] or route_text(md)[0]
    print(f"INGESTED {entry['id']} [{locator}] via {engine}: {len(md)} chars "
          f"-> pipeline {sid}, distill {distill_path.name}, route -> {', '.join(bots)}",
          file=sys.stderr)
    return 0

def cmd_search(a):
    sys.path.insert(0, str(PIPELINE_DIR))
    import cortex_pipeline as cp
    cp.search(a.query, a.top)
    bots, hits = route_text(a.query)
    print(f"\nrouting hint for this topic -> {', '.join(bots)}")
    return 0

def cmd_stats(a):
    reg = load_registry(); state = load_state()
    print(f"registered sources: {len(reg['sources'])} "
          f"(approved: {sum(1 for s in reg['sources'] if s['approved'])})")
    print(f"ingested (state): {len(state)}")
    for sid, st in state.items():
        print(f"  {sid}: {st['chars']} chars via {st['engine']} "
              f"hash={st['content_hash'][:12]}")
    print(f"scheduler_enabled: {reg['policy']['scheduler_enabled']} (design only)")
    return 0

# ---------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(prog="cortex_brain",
        description="Cortex BRAIN approved-source ingest framework ($0, scheduler disabled)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("add-source", help="register a source (requires --approved)")
    s.add_argument("locator", help="public URL or local file path")
    s.add_argument("--approved", action="store_true",
                   help="operator-approved flag; REQUIRED")
    s.add_argument("--approved-by", default="operator")
    s.add_argument("--type", choices=list(ADAPTERS), default=None)
    s.add_argument("--tags", default="")
    s.add_argument("--bots", default="", help=f"comma list from {BOTS}")
    s.add_argument("--cadence", default="manual",
                   help="manual|daily|weekly (design only until scheduler approved)")
    s.add_argument("--notes", default="")
    s.set_defaults(fn=cmd_add_source)

    s = sub.add_parser("list-sources"); s.set_defaults(fn=cmd_list_sources)

    s = sub.add_parser("ingest")
    s.add_argument("--source-id", default=None)
    s.add_argument("--all-approved", action="store_true")
    s.add_argument("--force", action="store_true", help="re-index even if hash unchanged")
    s.set_defaults(fn=cmd_ingest)

    import free_apis
    s = sub.add_parser("api", help="no-signup free APIs: "
                       + "; ".join(f"{k}={v[2]}" for k, v in free_apis.APIS.items()))
    s.add_argument("name", choices=sorted(free_apis.APIS))
    s.add_argument("query", help="search query, wiki title, or full URL for jina")
    s.add_argument("--limit", type=int, default=5)
    s.add_argument("--ingest", action="store_true",
                   help="index result into Cortex memory (requires --approved)")
    s.add_argument("--approved", action="store_true",
                   help="operator-approved flag; REQUIRED with --ingest")
    s.add_argument("--force", action="store_true", help="re-index even if hash unchanged")
    s.add_argument("--tags", default="")
    s.add_argument("--bots", default="", help=f"comma list from {BOTS}")
    s.set_defaults(fn=cmd_api)

    s = sub.add_parser("search"); s.add_argument("query")
    s.add_argument("--top", type=int, default=5); s.set_defaults(fn=cmd_search)

    s = sub.add_parser("route"); s.add_argument("text"); s.set_defaults(fn=cmd_route)
    s = sub.add_parser("stats"); s.set_defaults(fn=cmd_stats)

    a = p.parse_args()
    return a.fn(a)

if __name__ == "__main__":
    sys.exit(main())
