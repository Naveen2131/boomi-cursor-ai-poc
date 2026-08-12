# Web UI Demo Guide — Boomi Integration Studio

Interactive Streamlit UI for presenting the upgraded Boomi + Cursor AI POC.

---

## Launch

```powershell
pip install -r requirements.txt
python -m streamlit run app.py
```

Or double-click **`run_ui.bat`**.

Opens at: **http://localhost:8501**

---

## UI pages

| Page | Demo action | What to show |
|------|-------------|--------------|
| **Home** | Open first | New capabilities overview |
| **Process Studio** | Load sample → review findings | Quality score, fix checklist, naming violations |
| **Flow Diagram** | View interactive tab | Animated PyVis process graph |
| **Doc Generator** | Generate from process | Comprehensive TDD with Mermaid + quality summary |
| **Naming Standards** | Browse rules | Official Boomi naming conventions |
| **Flow Playground** | Add shapes + connect | Live diagram builder |
| **Deployment** | Generate checklist + GO/NO-GO | Release readiness |

---

## Recommended 5-minute demo

1. **Process Studio** (2 min)
   - Click **Load sample Order_Sync_Main**
   - Show quality score (expect warnings: orphan shape, decision not a question, no prefix)
   - Walk through fix checklist items

2. **Flow Diagram** (1 min)
   - Open interactive tab — drag/zoom the animated graph
   - Show orphan `tmp test map` disconnected from main flow

3. **Doc Generator** (1 min)
   - Generate comprehensive document from loaded process
   - Download Markdown

4. **Naming Standards** (30 sec)
   - Expand step naming rules from Boomi official doc

5. **Flow Playground** (30 sec)
   - Add a Map shape, connect Start → Map → Stop

---

## What the quality analyzer checks

- **Unused/orphan shapes** — not reachable from Start
- **Dead ends** — no path to Stop
- **Naming** — generic labels, missing prefixes, decision not phrased as question
- **Structure** — 20+ shapes without subprocess recommendation
- **Error handling** — connectors without Try/Catch
- **Maps** — non-descriptive map names

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `pyvis` not found | `pip install pyvis` |
| Interactive diagram blank | Refresh page; check browser console |
| Quality score low on sample | Expected — sample has intentional issues for demo |
