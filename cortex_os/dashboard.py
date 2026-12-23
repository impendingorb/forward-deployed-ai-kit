"""Generate a static HTML dashboard from live OS stats (stdlib, $0)."""
import html, json, pathlib

def render(stats, out_path):
    cards="".join(
        f'<div class="card"><div class="n">{html.escape(str(v))}</div>'
        f'<div class="l">{html.escape(k)}</div></div>'
        for k,v in stats.items() if not isinstance(v,(dict,list)))
    detail=html.escape(json.dumps(stats,indent=2))
    page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Cortex OS Dashboard — ImpendingOrb</title>
<style>body{{font-family:system-ui;background:#0b0f17;color:#e6edf3;margin:2rem}}
.grid{{display:flex;gap:1rem;flex-wrap:wrap}}.card{{background:#131a26;
border:1px solid #24304a;border-radius:12px;padding:1rem 1.4rem}}
.n{{font-size:2rem;font-weight:700}}.l{{color:#8b98b8}}pre{{background:#0e1420;
padding:1rem;border-radius:12px;overflow:auto}}</style></head><body>
<h1>Cortex OS Dashboard</h1><p>By ImpendingOrb · generated from live stats ·
demo data fictional · core path $0</p><div class="grid">{cards}</div>
<h2>Detail</h2><pre>{detail}</pre></body></html>"""
    p=pathlib.Path(out_path); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(page); return str(p)
