# Usage Guide — Boomi + Cursor AI POC

**Start here** if you cloned the repo and want to know how to use it end-to-end.

---

## Recommended title (for submission & presentations)

| Context | Title |
|---------|-------|
| **AI enablement submission** | AI-Accelerated Boomi Integration Lifecycle |
| **Full submission title** | AI-Accelerated Boomi Integration Lifecycle — A Cursor AI Enablement POC |
| **Presentation / demo** | Boomi + Cursor AI: Faster Deployments, Docs & Reviews |
| **One-line subtitle** | Automating deployment checklists, process documentation, and readiness reviews using Cursor AI |

---

## Who should use what

| Role | Primary use | Key files / commands |
|------|-------------|----------------------|
| **Boomi developer** | Document processes from XML exports; review maps and error paths | `scripts/analyze_process_export.py`, `prompts/process-documentation.md` |
| **Release manager** | Generate and track deployment checklists; GO/NO-GO before PROD | `scripts/generate_boomi_checklist.py`, `scripts/validate_deployment_readiness.py`, `prompts/deployment-readiness-review.md` |
| **Ops / support** | Analyze execution logs and failed runs | `prompts/error-log-analysis.md` |
| **Tech lead / architect** | Customize checklists, rules, and prompts for the team | `config/release_example.json`, `.cursor/rules/boomi-integration.mdc`, `prompts/` |
| **New joiner** | Learn the POC on sample data before touching real processes | `samples/process-export/`, this guide → Quick start below |

---

## Prerequisites

1. **Python 3.10+** installed
2. **[Cursor IDE](https://cursor.com)** installed (for AI-assisted workflows)
3. Git (to clone the repo)

---

## One-time setup

```powershell
git clone https://github.com/Naveen2131/boomi-cursor-ai-poc.git
cd boomi-cursor-ai-poc

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

Open the cloned folder in **Cursor IDE** as the workspace root. Cursor automatically loads `.cursor/rules/boomi-integration.mdc`.

---

## Launch the demo UI

Best for presentations and team demos:

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Or double-click **`run_ui.bat`** on Windows.

| UI page | What it does |
|---------|--------------|
| **Home** | Overview and recommended 5-min demo flow |
| **Checklist** | Generate Excel + view progress by phase |
| **Process Docs** | Analyze sample or uploaded Boomi XML |
| **Readiness** | GO / NO-GO deployment validation |
| **Boomi API** | Fetch process XML from your Boomi account (Phase 2) |

---

## 5-minute quick start (try the POC now)

Run these two commands on the included sample data:

```powershell
python scripts/generate_boomi_checklist.py
python scripts/analyze_process_export.py samples/process-export/Order_Sync_Main__process.xml
```

Open the generated files:

- `output/Boomi_Deployment_Checklist.xlsx` — deployment checklist (12 sheets)
- `output/docs/Order_Sync_Main.md` — auto-generated process summary

Optional readiness check:

```powershell
python scripts/validate_deployment_readiness.py --summary output/checklist_summary.json
```

The sample checklist includes pending items, so you will likely see **NO-GO** — that is expected for the demo.

---

## End-to-end workflows

### Workflow 1: Deployment checklist for a release

**When:** Planning or executing a Boomi PROD deployment.

1. Generate the checklist:
   ```powershell
   python scripts/generate_boomi_checklist.py
   ```
2. Open `output/Boomi_Deployment_Checklist.xlsx`.
3. Replace example values (Change ID, package name, environment, runtime, etc.).
4. Set **Status** per row: Done / In Progress / Pending / N/A.
5. Validate readiness:
   ```powershell
   python scripts/validate_deployment_readiness.py --summary output/checklist_summary.json
   ```
6. (Optional) In Cursor, paste `prompts/deployment-readiness-review.md` and attach `output/checklist_summary.json` for an AI risk review.

**Outputs:**

| File | Purpose |
|------|---------|
| `output/Boomi_Deployment_Checklist.xlsx` | Human-editable checklist for the release |
| `output/checklist_summary.json` | Auto-generated JSON for validation and AI review |

> **Note:** `checklist_summary.json` is created automatically when you run the generator. Re-run the generator after changing checklist defaults in the script. If you only edit Excel by hand, update the JSON manually or re-export via a future script enhancement.

---

### Workflow 2: Document a Boomi process

**When:** Handover, audit, change impact analysis, or onboarding.

1. In Boomi: open the process → **Revision History** → **View XML** (or export via Platform API).
2. Save the XML locally. Do **not** commit files containing real credentials or production secrets.
3. Run the analyzer:
   ```powershell
   python scripts/analyze_process_export.py path\to\YourProcess__process.xml
   ```
4. Review `output/docs/YourProcess.md` (shapes, connections, maps, data flow).
5. In Cursor Chat (`Ctrl+L` / `Cmd+L`):
   - Copy the prompt from `prompts/process-documentation.md`
   - Attach your process XML and the generated `.md` file
   - Ask Cursor to produce a full technical design document / runbook
6. Save the AI output to your wiki or `output/docs/`.

**Expected AI output:** business purpose, data flow, error handling, dependencies, operational runbook.

---

### Workflow 3: Execution log / error analysis

**When:** A process failed or is degraded in TEST/PROD.

1. Copy an execution log excerpt from Boomi Process Reporting.
2. **Sanitize** customer data and secrets before pasting anywhere.
3. In Cursor, open `prompts/error-log-analysis.md`.
4. Paste the log excerpt (or attach a temp file).
5. Optionally attach the related process XML for shape context.

**Expected AI output:** failure point, root cause, immediate fix, long-term prevention.

---

### Workflow 4: Customize for your release

**When:** Preparing a specific deployment (e.g. ORDERS-INT-v2.5.0).

1. Edit `config/release_example.json` with your change ID, package, environment, and process list.
2. In Cursor, use `prompts/checklist-customization.md` to add release-specific checklist items.
3. Or ask Cursor to update `SHEETS` in `scripts/generate_boomi_checklist.py`.
4. Regenerate:
   ```powershell
   python scripts/generate_boomi_checklist.py
   ```

---

### Workflow 5: Onboard a new Boomi developer

1. Share this guide and the [README](../README.md).
2. Have them run the **5-minute quick start** on sample data.
3. Walk through **Workflow 2** once with a sanitized real process (if available).
4. Point them to `docs/CURSOR_AI_WORKFLOWS.md` for deeper workflows.

---

## Prompt library reference

| Task | Prompt file |
|------|-------------|
| Full process documentation | `prompts/process-documentation.md` |
| Pre-deploy GO/NO-GO review | `prompts/deployment-readiness-review.md` |
| Execution log / error analysis | `prompts/error-log-analysis.md` |
| Customize checklist for a release | `prompts/checklist-customization.md` |

---

## Presentation & submission materials

| Document | Use for |
|----------|---------|
| [AI_ENABLEMENT_USE_CASE.md](AI_ENABLEMENT_USE_CASE.md) | Leadership submission — problem, solution, benefits |
| [DEMO_SCRIPT.md](DEMO_SCRIPT.md) | 15-minute live demo walkthrough |
| [PRESENTATION_OUTLINE.md](PRESENTATION_OUTLINE.md) | Slide deck outline |
| [CURSOR_AI_WORKFLOWS.md](CURSOR_AI_WORKFLOWS.md) | Detailed Cursor-specific workflows |

**Suggested demo order (15 min):**

1. Run checklist generator → show Excel
2. Run process analyzer → show Markdown
3. Cursor: `process-documentation.md` → show AI output
4. Run `validate_deployment_readiness.py` → show GO/NO-GO

---

## Security reminders

- Never commit real credentials, connection strings, or production XML with secrets.
- Use vault path references in checklists (e.g. CyberArk), not literal passwords.
- Sanitize logs and exports before pasting into Cursor chat.
- Sample data in `samples/` is synthetic — safe for demos and GitHub.

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: openpyxl` | Run `pip install -r requirements.txt` inside your venv |
| Cursor rules not applying | Open the repo root as the workspace in Cursor IDE |
| `validate_deployment_readiness.py` file not found | Run `generate_boomi_checklist.py` first to create `output/checklist_summary.json` |
| NO-GO on sample data | Expected — sample checklist has intentional pending items (e.g. P-06) |

---

## Next steps after the POC

1. Pilot with one real (sanitized) process and one real release checklist.
2. Customize `config/release_example.json` and team rules in `.cursor/rules/boomi-integration.mdc`.
3. Add domain-specific prompts under `prompts/` (B2B EDI, API review, etc.).
4. **Phase 2:** Connect to Boomi Platform API — see [PHASE2_BOOMI_API.md](PHASE2_BOOMI_API.md).

---

## Phase 2: Connect to your Boomi account (optional)

Phase 1 works **without** any Boomi credentials (manual XML export).  
Phase 2 adds automated download via the **Boomi Platform API**.

### Setup (one-time)

```powershell
copy .env.example .env
# Edit .env with your Account ID, email, and API token
pip install -r requirements.txt
```

### Fetch a process from Boomi

```powershell
python scripts/fetch_boomi_component.py YOUR-COMPONENT-UUID --analyze
```

| File | Purpose |
|------|---------|
| `.env.example` | Template (safe to commit) |
| `.env` | Your credentials (**never commit**) |
| `exports/` | Downloaded XML (gitignored) |

Full guide: **[PHASE2_BOOMI_API.md](PHASE2_BOOMI_API.md)** — token creation, component ID, troubleshooting.

---

**Repository:** https://github.com/Naveen2131/boomi-cursor-ai-poc
