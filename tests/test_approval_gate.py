import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]

def test_add_source_refused_without_approved():
    r = subprocess.run([sys.executable, "cortex_brain.py", "add-source",
                        "../demo/glowsip-brief.md"],
                       cwd=ROOT / "cortex", capture_output=True, text=True)
    assert r.returncode == 2
    assert "REFUSED" in (r.stdout + r.stderr)
