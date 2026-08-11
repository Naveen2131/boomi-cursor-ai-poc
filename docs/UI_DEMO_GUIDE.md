# Web UI Demo Guide

Interactive Streamlit UI for presenting the Boomi + Cursor AI POC.

---

## Launch

```powershell
pip install -r requirements.txt
python -m streamlit run app.py
```

Or double-click **`run_ui.bat`** (Windows).

Opens at: **http://localhost:8501**

---

## UI pages

| Page | Demo action | What to show |
|------|-------------|--------------|
| **Home** | Open first | Overview, metrics, 5-min demo flow |
| **Checklist** | Click **Generate Checklist** | Phase progress table, download Excel |
| **Process Docs** | Select **Sample process** → **Analyze** | Shape inventory + Markdown doc |
| **Readiness** | Click **Run Readiness Validation** | Big **NO-GO** badge (expected on sample) |
| **Boomi API** | Enter credentials + Component ID | Live fetch from Boomi (Phase 2) |

---

## Recommended 5-minute demo script

1. **Home** (30 sec) — explain the problem and four capabilities
2. **Checklist** (1 min) — generate, show 52 items across 11 phases, download Excel
3. **Process Docs** (1.5 min) — analyze sample `Order_Sync_Main`, show shape table
4. **Readiness** (1 min) — run validation, explain NO-GO and blocking items
5. **Wrap-up** (1 min) — mention Cursor AI prompts for full docs and runbooks

---

## Tips for presentations

- Pre-run **Checklist** and **Process Docs** before the meeting (faster demo)
- **Readiness** NO-GO is intentional — explains why validation matters
- For **Boomi API**, have `.env` configured or enter credentials in the UI expander
- Full-screen the browser (F11) for a cleaner look
- Pair with Cursor IDE open on the side for the AI prompt demo

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `streamlit` not found | Use `python -m streamlit run app.py` |
| Port 8501 in use | `python -m streamlit run app.py --server.port 8502` |
| Import errors | Run from repo root; `pip install -r requirements.txt` |
