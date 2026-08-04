# Cursor AI Workflows for Boomi Developers

Step-by-step guides for using this repo with Cursor IDE.

---

## Prerequisites

1. Install [Cursor](https://cursor.com)
2. Clone this repo and open it as the workspace root
3. Cursor automatically loads `.cursor/rules/boomi-integration.mdc`

---

## Workflow 1: Document a Boomi Process

### Steps

1. Export process XML from Boomi (Revision History → View XML)
2. Save to `samples/process-export/` or a team folder (never commit secrets)
3. Run the analyzer:
   ```bash
   python scripts/analyze_process_export.py path/to/your_process__process.xml
   ```
4. Open Cursor Chat (`Ctrl+L` / `Cmd+L`)
5. Copy prompt from `prompts/process-documentation.md`
6. Attach:
   - The process XML file
   - The generated `output/docs/*.md` file
7. Review and save AI output to your wiki or `output/docs/`

### Expected output

- Data flow narrative
- Shape-by-shape purpose
- Error handling summary
- Operational runbook (restart, replay, escalation)

---

## Workflow 2: Pre-Deploy Readiness Review

### Steps

1. Generate checklist: `python scripts/generate_boomi_checklist.py`
2. Fill Status column in Excel for your release
3. Export summary (or use the example `output/checklist_summary.json`)
4. In Cursor, paste `prompts/deployment-readiness-review.md`
5. Attach checklist summary or paste pending items
6. Ask: *"Are we safe to deploy to PROD tonight?"*

### Expected output

- Blocking vs non-blocking items
- Risk assessment per pending item
- Suggested order for deploy steps
- Rollback triggers

---

## Workflow 3: Execution Log / Error Analysis

### Steps

1. Copy execution log excerpt from Boomi Process Reporting (sanitize customer data)
2. Paste into a temp file or directly in chat
3. Use `prompts/error-log-analysis.md`
4. Attach related process XML if available

### Expected output

- Root cause hypothesis
- Which shape/connector failed
- Remediation steps
- Prevention recommendations

---

## Workflow 4: Customize Checklist for Your Release

### Steps

1. Edit `config/release_example.json` with your change ID, package, environment
2. Ask Cursor:
   > "Update the SHEETS data in generate_boomi_checklist.py for release ORDERS-INT-v2.5.0 — add 2 validation items for the new SAP connection."
3. Review the diff before committing
4. Regenerate Excel

---

## Workflow 5: Onboard a New Boomi Developer

### Steps

1. Point them to this repo and README
2. Have them run both scripts on the sample export
3. Walk through one Cursor prompt (Workflow 1)
4. Share your team's Boomi Confluence links in `config/release_example.json` metadata

---

## Tips for Best Results

| Do | Don't |
|----|-------|
| Attach XML + generated MD together | Paste only vague descriptions |
| Use `@file` references in Cursor | Paste production passwords |
| Keep rules file updated with team standards | Ignore AI output without human review |
| Sanitize logs before pasting | Commit real connection configs |

---

## Extending the POC

Add new prompts under `prompts/` for your domain:

- `b2b-edi-review.md` — AS2 / X12 validation
- `map-complexity-review.md` — large transform maps
- `api-spec-to-profile.md` — OpenAPI → Boomi profile hints

Update `.cursor/rules/boomi-integration.mdc` when team conventions change.
