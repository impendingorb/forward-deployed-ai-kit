import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "cortex"))
import cortex_pipeline as cp
import cortex_brain as cb

def test_chunking_covers_text():
    text = "word " * 500
    chunks = cp.chunk_text(text)
    assert len(chunks) > 1 and all(chunks)

def test_tokens_drop_stopwords():
    toks = cp.tokens("The human approval gate for drafts")
    assert "human" in toks and "the" not in toks

def test_route_hooklab():
    hits = cb.route_text("tiktok ugc hooks creative testing")
    assert hits and hits[0][0] == "HookLab"

def test_route_default_cortex():
    hits = cb.route_text("unrelated zzz topic")
    assert not hits or hits[0][0] == "Cortex"

def test_source_id_stable():
    assert cb.source_id("https://example.com") == cb.source_id("https://example.com")
