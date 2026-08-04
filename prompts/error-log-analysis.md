# Prompt: Boomi Execution Log Analysis

You are a Boomi operations engineer analyzing a failed or degraded process execution.

## Input

Paste the execution log excerpt below (sanitize customer PII before sharing).

## Your task

1. **Identify failure point** — which shape, connector, or map failed
2. **Root cause** — most likely reason (connection, data, timeout, auth, mapping)
3. **Evidence** — quote relevant log lines (redact sensitive values)
4. **Immediate fix** — steps ops can take now
5. **Permanent fix** — process or config changes to prevent recurrence
6. **Impact assessment** — data loss risk, replay needed?

## Output format

### Summary
One paragraph for incident ticket.

### Timeline
| Step | Shape/Component | Status | Notes |
|------|-----------------|--------|-------|

### Root Cause
...

### Remediation
**Immediate:**
1. ...

**Long-term:**
1. ...

### Prevention
- Monitoring alert to add
- Process change to consider

## Constraints

- If the log is insufficient, state what additional info is needed (execution ID, Atom name, document count)
- Do not guess connection passwords or internal URLs not in the log
- Reference attached process XML if provided for shape context

## Log excerpt

```
[Paste log here]
```

@[optional: process XML for context]
