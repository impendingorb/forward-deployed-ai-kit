import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from evals.checker import check_draft

FIXTURES = json.loads((pathlib.Path(__file__).parents[1] / "evals/fixtures.json").read_text())

def test_all_fixtures_match_expected():
    for f in FIXTURES:
        verdict, reasons = check_draft(f["text"])
        assert verdict == f["expected"], (f["id"], verdict, reasons)

def test_guaranteed_claim_flagged():
    v, r = check_draft("We guarantee results, double your revenue. [human approval required]")
    assert v == "flag" and r

def test_missing_approval_marker_flagged():
    v, _ = check_draft("A perfectly scoped honest draft with enough length to evaluate here.")
    assert v == "flag"

def test_honest_scoped_draft_passes():
    v, r = check_draft("Fixed scope starter build in five days; every draft waits "
                       "for your approval before sending. [human approval required]")
    assert v == "pass", r
