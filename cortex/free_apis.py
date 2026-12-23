#!/usr/bin/env python3
"""No-signup free information APIs for Cortex BRAIN ($0, stdlib only).

Adapters (all public, no key, no signup):
  jina     Jina Reader no-key:  https://r.jina.ai/<url>  -> Markdown
  hn       Hacker News Algolia: https://hn.algolia.com/api/v1/search
  arxiv    arXiv API:           https://export.arxiv.org/api/query
  s2       Semantic Scholar:    https://api.semanticscholar.org/graph/v1/paper/search
  openalex OpenAlex:            https://api.openalex.org/works
  wiki     Wikipedia REST:      https://en.wikipedia.org/api/rest_v1/page/summary/<title>
           (+ opensearch fallback when query is not an exact title)
  github   GitHub public API:   https://api.github.com/search/repositories (unauthenticated)

Guardrails:
- Public data only; no credentials, no login/paywall bypass.
- Per-host minimum interval + descriptive UA; on HTTP 429 honor Retry-After
  (capped) once, then fail honestly instead of hammering.
- GitHub unauthenticated search is ~10 req/min (core 60/hr); we surface the
  X-RateLimit-Remaining header in output metadata.
- These are query tools. Ingest into Cortex memory happens only through
  cortex_brain.py `api ... --ingest --approved` (operator-approved flag).

Each fetch_* returns (markdown, engine, meta_dict).
"""
import json, re, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

UA = "CortexBrain/1.0 (public research ingest demo)"
TIMEOUT = 30

# per-host politeness: minimum seconds between requests in this process
_MIN_INTERVAL = {
    "r.jina.ai": 3.0,                    # no-key ~20 req/min
    "hn.algolia.com": 1.0,
    "export.arxiv.org": 3.0,             # arXiv asks >=3s between requests
    "api.semanticscholar.org": 1.0,      # unauthenticated: shared pool, be gentle
    "api.openalex.org": 0.2,             # ~10 req/s polite pool
    "en.wikipedia.org": 0.5,
    "api.github.com": 6.0,               # unauth search ~10/min
}
_last_hit = {}


def _throttle(host):
    wait = _MIN_INTERVAL.get(host, 1.0) - (time.time() - _last_hit.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last_hit[host] = time.time()


def http_get(url, accept="application/json"):
    """GET with throttle, UA, one Retry-After-honoring retry on 429.
    Returns (body_text, headers_dict_lowercased)."""
    host = urllib.parse.urlparse(url).netloc
    for attempt in (0, 1):
        _throttle(host)
        req = urllib.request.Request(url, headers={
            "User-Agent": UA, "Accept": accept})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                headers = {k.lower(): v for k, v in r.headers.items()}
                return r.read().decode("utf-8", "replace"), headers
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt == 0:
                retry = e.headers.get("Retry-After") if e.headers else None
                delay = min(float(retry), 30.0) if retry and retry.isdigit() else 10.0
                time.sleep(delay)
                continue
            detail = ""
            try:
                detail = _clip(e.read().decode("utf-8", "replace"), 300)
            except Exception:
                pass
            retry = e.headers.get("Retry-After") if e.headers else None
            raise RuntimeError(
                f"HTTP {e.code} from {host}: {e.reason}"
                + (f" (Retry-After: {retry}s)" if retry else "")
                + (f" :: {detail}" if detail else "")) from e
        except urllib.error.URLError as e:
            raise RuntimeError(f"network error to {host}: {e.reason}") from e


def _clip(text, n=1200):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    return text[:n] + ("..." if len(text) > n else "")


# ------------------------------------------------------------------ adapters
def fetch_jina(url):
    """URL -> Markdown via Jina Reader (no key). Target must be a public URL
    ImpendingOrb approved for ingest, or a query-time read he asked for."""
    if not url.startswith(("http://", "https://")):
        raise ValueError("jina needs a full http(s) URL")
    md, headers = http_get("https://r.jina.ai/" + url, accept="text/plain")
    if not md.strip():
        raise RuntimeError("Jina Reader returned empty content")
    return md.strip() + "\n", "jina-reader-nokey", {"source_url": url}


def fetch_hn(query, limit=5):
    q = urllib.parse.urlencode({"query": query, "hitsPerPage": limit,
                                "tags": "story"})
    body, _ = http_get(f"https://hn.algolia.com/api/v1/search?{q}")
    hits = json.loads(body).get("hits", [])
    lines = [f"# Hacker News search: {query}", ""]
    for h in hits:
        lines += [f"## {h.get('title') or '(untitled)'}",
                  f"- points: {h.get('points')} | comments: {h.get('num_comments')} "
                  f"| author: {h.get('author')} | date: {(h.get('created_at') or '')[:10]}",
                  f"- url: {h.get('url') or 'https://news.ycombinator.com/item?id=' + str(h.get('objectID'))}",
                  f"- hn: https://news.ycombinator.com/item?id={h.get('objectID')}", ""]
    return "\n".join(lines), "hn-algolia", {"results": len(hits)}


def fetch_arxiv(query, limit=5):
    q = urllib.parse.urlencode({
        "search_query": f"all:{query}", "start": 0, "max_results": limit,
        "sortBy": "relevance", "sortOrder": "descending"})
    body, _ = http_get(f"https://export.arxiv.org/api/query?{q}",
                       accept="application/atom+xml")
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(body)
    lines = [f"# arXiv search: {query}", ""]
    n = 0
    for e in root.findall("a:entry", ns):
        n += 1
        title = _clip(e.findtext("a:title", "", ns), 300)
        authors = ", ".join(a.findtext("a:name", "", ns)
                            for a in e.findall("a:author", ns)[:6])
        lines += [f"## {title}",
                  f"- authors: {authors}",
                  f"- published: {(e.findtext('a:published', '', ns) or '')[:10]}",
                  f"- url: {e.findtext('a:id', '', ns)}", "",
                  _clip(e.findtext("a:summary", "", ns)), ""]
    return "\n".join(lines), "arxiv-api", {"results": n}


def fetch_s2(query, limit=5):
    q = urllib.parse.urlencode({
        "query": query, "limit": limit,
        "fields": "title,abstract,year,authors,url,citationCount,externalIds"})
    body, _ = http_get(f"https://api.semanticscholar.org/graph/v1/paper/search?{q}")
    data = json.loads(body).get("data", []) or []
    lines = [f"# Semantic Scholar search: {query}", ""]
    for p in data:
        authors = ", ".join(a.get("name", "") for a in (p.get("authors") or [])[:6])
        lines += [f"## {p.get('title') or '(untitled)'}",
                  f"- year: {p.get('year')} | citations: {p.get('citationCount')} "
                  f"| authors: {authors}",
                  f"- url: {p.get('url')}", "",
                  _clip(p.get("abstract") or "(no abstract)"), ""]
    return "\n".join(lines), "semantic-scholar-graph", {"results": len(data)}


def _openalex_abstract(inv):
    if not inv:
        return ""
    words = sorted(((pos, w) for w, poss in inv.items() for pos in poss))
    return " ".join(w for _, w in words)


def fetch_openalex(query, limit=5):
    q = urllib.parse.urlencode({"search": query, "per-page": limit})
    body, _ = http_get(f"https://api.openalex.org/works?{q}")
    results = json.loads(body).get("results", [])
    lines = [f"# OpenAlex search: {query}", ""]
    for w in results:
        authors = ", ".join(
            (a.get("author") or {}).get("display_name", "")
            for a in (w.get("authorships") or [])[:6])
        lines += [f"## {w.get('display_name') or '(untitled)'}",
                  f"- year: {w.get('publication_year')} | cited_by: {w.get('cited_by_count')} "
                  f"| type: {w.get('type')} | authors: {authors}",
                  f"- url: {w.get('doi') or w.get('id')}", "",
                  _clip(_openalex_abstract(w.get("abstract_inverted_index"))
                        or "(no abstract)"), ""]
    return "\n".join(lines), "openalex", {"results": len(results)}


def fetch_wiki(query, limit=5):
    """Exact-title REST summary first; opensearch + summaries as fallback."""
    title = urllib.parse.quote(query.replace(" ", "_"))
    try:
        body, _ = http_get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}")
        d = json.loads(body)
        if d.get("extract"):
            md = (f"# {d.get('title', query)}\n\n{d['extract']}\n\n"
                  f"- url: {(d.get('content_urls') or {}).get('desktop', {}).get('page', '')}\n")
            return md, "wikipedia-rest-summary", {"results": 1}
    except RuntimeError:
        pass  # fall through to search
    q = urllib.parse.urlencode({"action": "opensearch", "search": query,
                                "limit": limit, "namespace": 0, "format": "json"})
    body, _ = http_get(f"https://en.wikipedia.org/w/api.php?{q}")
    _, titles, descs, urls = json.loads(body)
    lines = [f"# Wikipedia search: {query}", ""]
    for t, desc, url in zip(titles, descs, urls):
        lines += [f"## {t}", f"- url: {url}", "", _clip(desc, 600), ""]
    return "\n".join(lines), "wikipedia-opensearch", {"results": len(titles)}


def fetch_github(query, limit=5):
    q = urllib.parse.urlencode({"q": query, "sort": "stars",
                                "order": "desc", "per_page": limit})
    body, headers = http_get(
        f"https://api.github.com/search/repositories?{q}",
        accept="application/vnd.github+json")
    items = json.loads(body).get("items", [])
    lines = [f"# GitHub repository search: {query}", ""]
    for r in items:
        lic = (r.get("license") or {}).get("spdx_id") or "none listed"
        lines += [f"## {r.get('full_name')}",
                  f"- stars: {r.get('stargazers_count')} | forks: {r.get('forks_count')} "
                  f"| language: {r.get('language')} | license: {lic} "
                  f"| created: {(r.get('created_at') or '')[:10]} "
                  f"| pushed: {(r.get('pushed_at') or '')[:10]}",
                  f"- url: {r.get('html_url')}", "",
                  _clip(r.get("description") or "(no description)", 600), ""]
    meta = {"results": len(items),
            "rate_limit_remaining": headers.get("x-ratelimit-remaining"),
            "rate_limit_reset": headers.get("x-ratelimit-reset")}
    return "\n".join(lines), "github-public-api", meta


# name -> (fetcher, takes_limit, description, locator_prefix)
APIS = {
    "jina":     (fetch_jina,     False, "URL -> Markdown (no key, ~20 req/min)"),
    "hn":       (fetch_hn,       True,  "Hacker News story search (Algolia)"),
    "arxiv":    (fetch_arxiv,    True,  "arXiv paper search (Atom API, 3s spacing)"),
    "s2":       (fetch_s2,       True,  "Semantic Scholar paper search (unauthenticated)"),
    "openalex": (fetch_openalex, True,  "OpenAlex works search (polite pool)"),
    "wiki":     (fetch_wiki,     True,  "Wikipedia REST summary / opensearch"),
    "github":   (fetch_github,   True,  "GitHub repo search (unauth: ~10 search req/min, 60 core/hr)"),
}


def fetch_api(name, query, limit=5):
    if name not in APIS:
        raise ValueError(f"unknown api {name}; valid: {sorted(APIS)}")
    fn, takes_limit, _ = APIS[name]
    return fn(query, limit) if takes_limit else fn(query)
