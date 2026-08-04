# Prompt: Customize Deployment Checklist

Help me customize the Boomi deployment checklist for an upcoming release.

## Release details

- **Change ID:** [e.g., CHG-2026-01500]
- **Package:** [e.g., ORDERS-INT-v2.5.0]
- **Environment:** [PROD / UAT]
- **Deploy window:** [date/time timezone]
- **Processes in scope:** [list process names]
- **New connections or extensions:** [list any new items]

## What I need

1. Suggest additional checklist items specific to this release (add to appropriate phase)
2. Identify items from the standard checklist that are N/A for this release
3. Draft the Overview "Release Snapshot" values for the Excel workbook
4. List stakeholders to notify (by role, not personal emails unless I provide them)

## Constraints

- Follow the 11-phase deployment model in this repo
- Never include real secrets — use vault path placeholders
- Keep item IDs consistent with existing pattern (D-01, S-01, etc.)

## Reference

@scripts/generate_boomi_checklist.py
@config/release_example.json
