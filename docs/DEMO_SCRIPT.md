# 15-Minute Demo Script — Boomi + Cursor AI POC

Use this script for team presentations or leadership demos.

---

## Setup (before the meeting)

1. Clone repo and run `pip install -r requirements.txt`
2. Pre-generate outputs so demo is fast:
   ```bash
   python scripts/generate_boomi_checklist.py
   python scripts/analyze_process_export.py samples/process-export/Order_Sync_Main__process.xml
   ```
3. Open repo in **Cursor IDE**
4. Have `output/Boomi_Deployment_Checklist.xlsx` ready to show

---

## Slide 1 — The Problem (2 min)

**Say:**

> "Every Boomi PROD deployment needs a 40-item checklist. Documentation for complex processes takes days. Knowledge is stuck with senior developers. We built a POC that combines Python automation with Cursor AI to cut this work by up to 75%."

**Show:** `docs/AI_ENABLEMENT_USE_CASE.md` — section 2 (challenges table)

---

## Slide 2 — The Solution (2 min)

**Say:**

> "We store Boomi exports, scripts, and AI prompts in GitHub. Cursor reads our team rules and helps generate docs, review checklists, and analyze logs — with full codebase context."

**Show:** Repository structure from README

---

## Demo Part 1 — Automated Checklist (3 min)

**Run (or show pre-generated):**

```bash
python scripts/generate_boomi_checklist.py
```

**Open:** `output/Boomi_Deployment_Checklist.xlsx`

**Highlight:**

- 11 phased tabs (Deployment Info → Sign-Off)
- Status dropdowns (Done / In Progress / Pending / N/A)
- Overview tab with progress rollup
- No secrets — vault path references only

**Say:**

> "What took 2–4 hours of copying from Confluence now takes 30 seconds. Teams customize example values per release."

---

## Demo Part 2 — Process Documentation (3 min)

**Run:**

```bash
python scripts/analyze_process_export.py samples/process-export/Order_Sync_Main__process.xml
```

**Open:** `output/docs/Order_Sync_Main.md`

**Highlight:**

- Shape inventory extracted from real Boomi XML structure
- Connectors and subprocess calls listed
- Ready for AI enhancement

**Say:**

> "The script gives us facts from the XML. Cursor AI turns this into human-readable documentation."

---

## Demo Part 3 — Cursor AI in Action (4 min)

**In Cursor chat, paste from `prompts/process-documentation.md` and attach:**

- `samples/process-export/Order_Sync_Main__process.xml`
- `output/docs/Order_Sync_Main.md`

**Ask Cursor:**

> "Generate a technical design document for this process including data flow, error handling, and operational runbook."

**Show:** `.cursor/rules/boomi-integration.mdc` — explain team rules auto-apply

**Optional second prompt** — paste `prompts/deployment-readiness-review.md` with pending checklist items

**Say:**

> "Cursor knows our Boomi conventions from the rules file. It won't suggest putting passwords in the checklist. It follows our deployment phase order."

---

## Demo Part 4 — Readiness Validation (1 min)

**Run:**

```bash
python scripts/validate_deployment_readiness.py --summary output/checklist_summary.json
```

**Say:**

> "Before go-live, we validate that all blocking items are Done. This catches gaps before PROD."

---

## Closing — Benefits & Ask (2 min)

**Say:**

> "Benefits: 75% faster checklists, 70% faster docs, consistent quality, GitHub audit trail, faster onboarding.
>
> This POC is on GitHub — clone it, try the scripts, use the prompts. We need 2 volunteers to pilot on the next release."

**Show:** Success criteria from `docs/AI_ENABLEMENT_USE_CASE.md` section 4

---

## Q&A Prep

| Question | Answer |
|----------|--------|
| Does this change Boomi runtime? | No — it's dev/release tooling only |
| Is data sent to external AI? | Cursor uses your configured model; follow org AI policy; never paste secrets |
| Works with our Git sync? | Yes — add exports to repo; scripts parse XML |
| Can we customize checklists? | Edit `config/release_example.json` and `SHEETS` in the generator script |
| What about MuleSoft / other iPaaS? | Same pattern: exports + rules + prompts |
