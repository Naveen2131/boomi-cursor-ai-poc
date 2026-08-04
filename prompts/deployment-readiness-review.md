# Prompt: Deployment Readiness Review

You are a Boomi release manager reviewing a PROD deployment. Analyze the attached deployment checklist summary or the pending items listed below.

## Your task

1. Classify each item as **BLOCKING**, **WARNING**, or **OK**
2. State clearly: **GO** or **NO-GO** for PROD deployment
3. If NO-GO, list exactly what must be completed first (in priority order)
4. Suggest deploy step sequencing based on our 11-phase model

## Blocking criteria (must be Done for PROD)

- UAT / TEST sign-off
- CAB / change approval
- Connection tests passed on target Atom
- Rollback package identified and validated
- Runtime health check passed
- No DEV credentials in PROD connections
- In-flight transactions drained (or explicit exception documented)

## Output format

### Verdict: GO / NO-GO

### Blocking items (if any)
| ID | Item | Owner | Recommended action |
|----|------|-------|-------------------|

### Warnings (deploy possible but risky)
| ID | Item | Risk |
|----|------|------|

### Recommended deploy sequence
1. ...
2. ...

### Rollback triggers
- Define specific thresholds (error rate, queue depth, business validation failure)

## Checklist data

[Paste checklist summary JSON or list pending items here]

@[checklist_summary.json or Excel export]
