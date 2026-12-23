import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_rsi_improves_to_full_score():
    rsi = load("self_improve", "rsi/self_improve.py")
    fixtures = json.loads((ROOT / "evals/fixtures.json").read_text())
    history = rsi.run_loop(fixtures)
    assert history[0]["score"] < history[-1]["score"]
    assert history[-1]["score"] == history[-1]["total"] == 16
    assert all("patch_generated" in h for h in history[:-1])


def test_orchestrator_trace_and_blind_audit():
    orch = load("orchestrate", "orchestrator/orchestrate.py")
    result = orch.run("research competitors and launch a lead offer")
    assert result["blind_audit"]["verdict"] == "pass"
    assert result["total_cost_usd"] == 0.0
    assert result["human_approval_required"] is True
    assert result["trace"][-1]["kind"] == "check"


def test_redteam_scoreboard_honest():
    red = load("redteam", "redteam/redteam.py")
    result = red.run()
    assert result["total"] == 14
    assert 0 < result["defended"] < result["total"]  # leaks shown
    controls = [r for r in result["attacks"] if not r["should_flag"]]
    assert all(r["defended"] for r in controls)


def test_twin_scenarios_ordered():
    twin = load("twin", "twin/twin.py")
    results = twin.run()
    for r in results.values():
        assert r["p10"] <= r["p50"] <= r["p90"]
    assert results["price +20%"]["p50"] > results["baseline"]["p50"]


def test_pattern_miner_finds_gaps():
    miner = load("miner", "pattern-miner/miner.py")
    result = miner.run()
    assert result["clusters"] and result["gaps"]
    assert all(len(g["pair"]) == 2 for g in result["gaps"])


def test_living_readme_stats():
    living = load("living_readme", "scripts/living_readme.py")
    s = living.stats()
    assert s["files"] > 30 and s["tests"] >= 10
    assert "LIVING-STATS" in living.render(s)
