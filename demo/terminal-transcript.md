# Demo terminal transcript

Real output, captured from a clean copy of this repo (fictional demo data).
No GIF, no staging: the refusal, ingest, search, and routing below are
exactly what the commands print.

```console
$ python3 evals/run_evals.py
F16 expected=pass actual=pass OK  handover + async

16/16 fixtures matched expected verdict (internal fixture set, not an external benchmark)

$ cd cortex
$ python3 cortex_brain.py add-source ../demo/glowsip-brief.md
REFUSED: add-source requires --approved (operator-approved flag). No source enters the registry without it.
$ python3 cortex_brain.py add-source ../demo/glowsip-brief.md --approved --tags demo
added approved source 648d83067762 [file] ../demo/glowsip-brief.md tags=['demo'] bots=[] cadence=manual
$ python3 cortex_brain.py ingest --all-approved
  indexed: 1 chunks (1 new) in cortex-pipeline store
INGESTED 648d83067762 [file] via file: 656 chars -> pipeline 8ecfab564677, distill 648d83067762.md
$ python3 cortex_brain.py search "human approval follow-up drafts"
query: human approval follow-up drafts | chunks searched: 1 | qdrant: unavailable (URLError); using local TF-IDF

[0.266] ../demo/glowsip-brief.md (../demo/glowsip-brief.md) chunk 0
# GlowSip brief (FICTIONAL demo business — not a real client)  GlowSip sells sparkling water direct to consumers. Leads arrive from ads and a contact form. Follow-up drafts must be approved by a human before sending — nothing auto-sends.  Rules for any draft: - Fixed scope, honest claims. Never guarantee results or revenue. - ROI is scenario math with stated assumptions, never a promise. - Every c

routing hint for this topic -> Cortex
$ python3 cortex_brain.py route "tiktok ugc hooks creative testing"
route -> HookLab
  HookLab: matched ['hook', 'ugc', 'tiktok', 'creative testing'] :: Turn into hook angles/variants + $5/day test plan; human approval before any ad spend/post.
```
