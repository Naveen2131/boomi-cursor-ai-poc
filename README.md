# Boomi + Cursor AI — Integration Enablement POC

A reusable proof-of-concept showing how **Cursor AI** accelerates common **Dell Boomi** integration tasks: process documentation, deployment readiness, and release checklists.

> **Use case owner:** Integration / Boomi team  
> **Status:** POC — ready for GitHub and team demos  
> **Stack:** Python 3.10+, Cursor IDE, Boomi AtomSphere exports

---

## What This POC Demonstrates

| Capability | Manual effort today | With this POC + Cursor AI |
|------------|--------------------|---------------------------|
| Deployment checklist for a release | 2–4 hours (copy/paste from Confluence) | **Minutes** — generated Excel with 11 phases |
| Process documentation from export | 1–2 days per complex process | **Minutes** — auto-summary + AI refinement |
| Pre-deploy readiness review | Ad-hoc, easy to miss items | **Structured** — validation script + AI review prompts |
| Onboarding new Boomi developers | Weeks reading tribal knowledge | **Guided** — rules, prompts, and samples in-repo |

---

## Quick Start

> **New to this POC?** See **[docs/USAGE_GUIDE.md](docs/USAGE_GUIDE.md)** for the full end-to-end guide, recommended title, and role-based usage.

### 1. Clone and install

```bash
git clone https://github.com/Naveen2131/boomi-cursor-ai-poc.git
cd boomi-cursor-ai-poc
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### Launch the demo UI (recommended for presentations)

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

**Boomi Integration Studio** includes:

| Page | Capability |
|------|------------|
| Process Studio | Quality score + fix checklist (naming, orphans, dead ends) |
| Flow Diagram | Interactive animated process visualization (PyVis) |
| Doc Generator | Auto TDD from XML or manual business overview |
| Naming Standards | Official Boomi naming conventions reference |
| Flow Playground | Draw and animate Boomi-style diagrams |
| Deployment | Checklist + GO/NO-GO readiness |

See **[docs/UI_DEMO_GUIDE.md](docs/UI_DEMO_GUIDE.md)** for the demo script.

### 2. Generate a deployment checklist (Excel)

```bash
python scripts/generate_boomi_checklist.py
```

Output: `output/Boomi_Deployment_Checklist.xlsx` — 12 sheets (Overview + 11 deployment phases).

### 3. Document a Boomi process from XML export

Export a process from Boomi (Revision History → View XML, or Platform API), save to `samples/process-export/`, then:

```bash
python scripts/analyze_process_export.py samples/process-export/Order_Sync_Main__process.xml
```

Output: `output/docs/Order_Sync_Main.md` — shape inventory, connectors, and AI-ready summary.

### 4. Validate deployment readiness

The checklist generator also writes `output/checklist_summary.json`. After updating checklist statuses (in Excel or in the script), validate:

```bash
python scripts/validate_deployment_readiness.py --summary output/checklist_summary.json
```

### 5. Use Cursor AI (the differentiator)

Open this repo in **Cursor IDE**. The `.cursor/rules/` file teaches the AI your Boomi conventions. Use prompts from `prompts/` — for example:

- Paste `prompts/process-documentation.md` and attach a process XML
- Paste `prompts/deployment-readiness-review.md` with your filled checklist
- Paste `prompts/error-log-analysis.md` with execution log snippets

See [docs/CURSOR_AI_WORKFLOWS.md](docs/CURSOR_AI_WORKFLOWS.md) for step-by-step demo flows.

### 6. Phase 2 — Connect to your Boomi account (optional)

To pull process XML automatically via the **Boomi Platform API** (no manual export):

1. Copy `.env.example` → `.env` and add your Account ID, email, and API token
2. Run:

```bash
python scripts/fetch_boomi_component.py YOUR-COMPONENT-UUID --analyze
```

See **[docs/PHASE2_BOOMI_API.md](docs/PHASE2_BOOMI_API.md)** for full setup, token creation, and troubleshooting.

---

## Repository Structure

```
boomi-cursor-ai-poc/
├── app.py                             # Streamlit demo UI
├── run_ui.bat                         # Windows launcher for UI
├── README.md                          # You are here
├── docs/
│   ├── USAGE_GUIDE.md                 # Start here — full how-to guide
│   ├── PHASE2_BOOMI_API.md            # Boomi Platform API setup (.env)
│   ├── AI_ENABLEMENT_USE_CASE.md      # Business case (for leadership)
│   ├── DEMO_SCRIPT.md                 # 15-minute presentation script
│   └── CURSOR_AI_WORKFLOWS.md         # Hands-on Cursor workflows
├── .cursor/rules/
│   └── boomi-integration.mdc          # Cursor AI rules for Boomi work
├── prompts/                           # Copy-paste prompts for Cursor chat
├── samples/process-export/            # Sanitized sample Boomi XML
├── scripts/                           # Runnable automation
│   ├── generate_boomi_checklist.py
│   ├── analyze_process_export.py
│   ├── validate_deployment_readiness.py
│   ├── boomi_api.py                   # Phase 2 API client
│   └── fetch_boomi_component.py       # Phase 2 download from Boomi
├── config/
│   └── release_example.json           # Customize per release
├── output/                            # Generated artifacts (gitignored)
└── requirements.txt
```

---

## Presentation Materials

For your AI enablement submission, share:

1. **[docs/USAGE_GUIDE.md](docs/USAGE_GUIDE.md)** — how to use the POC (start here for adopters)
2. **[docs/AI_ENABLEMENT_USE_CASE.md](docs/AI_ENABLEMENT_USE_CASE.md)** — business problem, solution, benefits
3. **[docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)** — live demo walkthrough
4. This README — technical quick start

---

## Security Notes

- **Never** commit real credentials, connection strings, or production XML with secrets.
- Copy `.env.example` to `.env` for Phase 2 API access — `.env` is gitignored.
- Sample exports in `samples/` are **synthetic** and contain no real endpoints or keys.
- Checklists reference vault paths only — never paste passwords into Excel or chat.

---

## License

Internal use / MIT — adjust per your organization's policy.
