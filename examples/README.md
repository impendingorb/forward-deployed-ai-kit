# Examples (all fictional)

Sample inputs for the demo. Every business, person, and number here is
invented for illustration and labeled fictional. No real client data.

| File | Use |
|---|---|
| `fictional-knowledge-base.md` | Approved-source ingest demo |
| `fictional-leads.csv` | Lead follow-up workflow input shape |
| `drafts-to-check.txt` | One draft per block for `draft-check` |

```bash
cd cortex
python3 cortex_brain.py add-source ../examples/fictional-knowledge-base.md --approved --tags example
python3 cortex_brain.py ingest --all-approved
python3 cortex_brain.py search "refund policy approval"
```
