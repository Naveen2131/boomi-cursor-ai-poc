# Prompt: Generate Technical Process Documentation

You are a senior Boomi integration architect. Using the attached process XML and/or the auto-generated analysis Markdown, produce a **Technical Design Document** for this process.

## Required sections

### 1. Executive Summary
- Business purpose (2–3 sentences)
- Systems involved
- Trigger type and frequency

### 2. Architecture Overview
- Mermaid diagram of data flow (source → Boomi → targets)
- List of all shapes with purpose (not just names)

### 3. Component Inventory
| Type | Name | Role |
|------|------|------|
| (fill from XML) | | |

### 4. Data Transformation
- Input profile / format
- Key field mappings (business-meaningful fields only)
- Output profile / format

### 5. Error Handling & Recovery
- Try/catch or error paths
- Retry configuration
- Alerting / notification shapes
- Idempotency considerations

### 6. Operational Runbook
- How to verify healthy execution
- Common failure scenarios and fixes
- Replay / reprocess procedure
- Escalation contacts (use placeholders: Integration Lead, Ops L2)

### 7. Deployment Notes
- Required connections and extensions
- Environment-specific DPPs
- Dependencies on other processes (start/stop order)

## Constraints

- Do NOT invent connection URLs or credentials
- Flag any shapes whose purpose is unclear from the XML
- Use Boomi shape terminology (connector, map, decision, branch, etc.)
- Keep language suitable for audit and handover documentation

## Attachments

@[process XML file]
@[generated analysis .md file]
