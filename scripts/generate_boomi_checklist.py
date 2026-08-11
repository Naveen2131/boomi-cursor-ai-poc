"""Generate Boomi Deployment Checklist.xlsx with one sheet per phase."""

from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HEADERS = [
    "ID",
    "Checklist Item",
    "Required Detail / Field",
    "Example Value",
    "Owner",
    "Status",
    "Notes",
]

# Sheet name -> rows (without category — category IS the sheet)
SHEETS: dict[str, list[list[str]]] = {
    "01_Deployment_Info": [
        ["D-01", "Deployment request ID", "Unique ticket / change ID", "CHG-2026-01482", "Release Manager", "Done", "Linked to ServiceNow"],
        ["D-02", "Release / package name", "Package or deployment label", "ORDERS-INT-v2.4.1", "Boomi Developer", "Done", "Semantic version preferred"],
        ["D-03", "Target environment", "DEV / TEST / UAT / PROD", "PROD", "Release Manager", "Done", "PROD requires CAB approval"],
        ["D-04", "Account / AtomSphere account", "Boomi account name & ID", "Acme Corp (accountId: 123456)", "Platform Admin", "Done", ""],
        ["D-05", "Planned deploy window", "Start–end (timezone)", "2026-07-28 22:00–23:00 IST", "Release Manager", "Done", "Maintenance window booked"],
        ["D-06", "Deployment type", "New / Update / Hotfix / Rollback", "Update", "Boomi Developer", "Done", "Incremental process update"],
    ],
    "02_Source_Control": [
        ["S-01", "Component versions locked", "Component name + revision", "Order Sync Process rev 47", "Boomi Developer", "Done", "Exported from TEST"],
        ["S-02", "Git / repo reference", "Repo + branch + commit SHA", "boomi-integrations / release/2.4.1 / a1b2c3d", "Boomi Developer", "Done", "If using Boomi CI/CD or Git sync"],
        ["S-03", "Package created & validated", "Package ID / name", "PKG-ORDERS-241", "Boomi Developer", "Done", "All dependents included"],
    ],
    "03_Inventory": [
        ["I-01", "Processes to deploy", "Process name list", "Order_Sync_Main; Order_Ack_Listener", "Boomi Developer", "Done", "2 processes"],
        ["I-02", "Subprocesses / maps / profiles", "Dependent component list", "Map_Order_JSON_to_XML rev 12; Profile_OrderJSON rev 8", "Boomi Developer", "Done", "Verify shared components"],
        ["I-03", "API / listener components", "API name, endpoint, method", "POST /v1/orders (API Service: Orders API)", "API Owner", "In Progress", "Confirm gateway route"],
        ["I-04", "Scheduled processes", "Cron / schedule expression", "Every 15 min (0 */15 * * * ?)", "Boomi Developer", "Done", "Disable during cutover if needed"],
        ["I-05", "Flows to pause / stop first", "Process names to undeploy or disable", "Order_Sync_Main (legacy rev 40)", "Ops Lead", "Pending", "Stop before new package attach"],
    ],
    "04_Runtime": [
        ["R-01", "Target Atom / Molecule / Cloud", "Runtime name + ID", "PROD-Molecule-East (ID: atom-98765)", "Platform Admin", "Done", "HA molecule cluster"],
        ["R-02", "Runtime health check", "Status, queue depth, disk", "Online; queue 12; disk 48% used", "Ops Lead", "Done", "Checked 1h before window"],
        ["R-03", "Runtime version compatibility", "Atom version vs feature needs", "Atom 5.0.3 compatible with package", "Platform Admin", "Done", ""],
        ["R-04", "Environment attachment", "Environment ↔ Atom mapping", "PROD env attached to PROD-Molecule-East", "Platform Admin", "Done", ""],
    ],
    "05_Connections": [
        ["C-01", "Connection inventory reviewed", "Connection name + type", "SAP_S4_PROD (SAP); SFTP_Orders_PROD", "Integration Lead", "Done", "No DEV credentials in PROD"],
        ["C-02", "Credentials / secrets updated", "Vault / extension source", "CyberArk path: /prod/boomi/sap", "Security Admin", "Done", "Rotated 2026-07-01 — never paste secrets"],
        ["C-03", "Connection test successful", "Test result per connection", "SAP_S4_PROD: Pass; SFTP: Pass", "Boomi Developer", "Done", "Tested from target Atom"],
        ["C-04", "Certificates / SSL", "Cert name, expiry", "sap-prod.pem expires 2027-03-15", "Security Admin", "Done", "Installed on Atom truststore"],
        ["C-05", "Network / firewall / IP allowlist", "Ports, IPs, allowlist ticket", "TCP 443 to api.sap.acme.com; FW-8821", "Network Team", "Done", ""],
    ],
    "06_Extensions": [
        ["E-01", "Environment extensions set", "Extension keys + values (non-secret)", "orders.batch.size=500; retry.max=3", "Boomi Developer", "Done", "PROD-specific values"],
        ["E-02", "Dynamic process properties", "DPP name + expected value", "DPP_TARGET_SYSTEM=S4HANA_PROD", "Boomi Developer", "Done", ""],
        ["E-03", "Document / process properties", "Property map reviewed", "doc.property.OrderId mapped", "Boomi Developer", "Done", ""],
        ["E-04", "Partner / trading partner config", "Partner name + AS2/EDI IDs", "Partner: Contoso; AS2 ID: CONTOSO_PROD", "B2B Analyst", "N/A", "Not used in this release"],
    ],
    "07_Pre_Deploy": [
        ["P-01", "UAT / TEST sign-off complete", "Sign-off evidence link", "UAT-SIGNOFF-882.pdf", "QA Lead", "Done", "Passed 2026-07-25"],
        ["P-02", "Code / peer review complete", "Review ticket / PR", "PR #318 approved by 2 reviewers", "Tech Lead", "Done", ""],
        ["P-03", "Change / CAB approval", "Approval ID + approver", "CAB-APP-2201 / Jane Doe", "Release Manager", "Done", "Required for PROD"],
        ["P-04", "Backup / previous package noted", "Prior package / revision", "ORDERS-INT-v2.4.0 (rev 40)", "Ops Lead", "Done", "Rollback target"],
        ["P-05", "Downstream stakeholders notified", "Teams / channels notified", "#orders-ops, SAP BASIS, Support L2", "Release Manager", "In Progress", "Send T-1h reminder"],
        ["P-06", "In-flight transactions drained", "Queue / pending doc count", "Pending docs = 0 on Atom", "Ops Lead", "Pending", "Check at window start"],
    ],
    "08_Deploy_Steps": [
        ["X-01", "Attach package to environment", "Environment + package", "PROD ← PKG-ORDERS-241", "Boomi Developer", "Pending", ""],
        ["X-02", "Deploy to Atom / Molecule", "Deploy action confirmation", "Deployed to PROD-Molecule-East", "Boomi Developer", "Pending", "Wait for deploy success"],
        ["X-03", "Enable / start listeners & schedules", "Components enabled", "Order_Ack_Listener ON; schedule ON", "Ops Lead", "Pending", ""],
        ["X-04", "Disable superseded components", "Old process undeployed", "Legacy Order_Sync_Main rev 40 undeployed", "Ops Lead", "Pending", "Avoid dual processing"],
    ],
    "09_Validation": [
        ["V-01", "Smoke test – happy path", "Test case ID + result", "TC-ORD-001 Pass (order 10004521)", "QA Lead", "Pending", "End-to-end order create"],
        ["V-02", "Error-path / negative test", "Test case ID + result", "TC-ORD-ERR-003 Pass (invalid SKU)", "QA Lead", "Pending", ""],
        ["V-03", "Process reporting / execution history", "Execution status check", "Last 5 runs: Complete", "Ops Lead", "Pending", "No unexpected errors"],
        ["V-04", "Atom queue & logs clean", "Queue depth / error log sample", "Queue 0; no new ERROR in 15 min", "Ops Lead", "Pending", ""],
        ["V-05", "Downstream system verification", "SAP / DB / API confirmation", "SAP order 4500123456 created", "Business Owner", "Pending", "Business smoke check"],
        ["V-06", "Monitoring / alerts configured", "Alert rule / dashboard", "Datadog: boomi.orders.error_rate", "SRE", "Pending", "PagerDuty route verified"],
    ],
    "10_Rollback": [
        ["B-01", "Rollback package identified", "Prior package / revision", "PKG-ORDERS-240 / rev 40", "Ops Lead", "Done", "Pre-staged"],
        ["B-02", "Rollback decision criteria", "Go / No-Go thresholds", "Abort if >5% error rate in 15 min", "Release Manager", "Done", ""],
        ["B-03", "Rollback steps documented", "Runbook link", "Confluence: Boomi-RB-Orders-v2", "Ops Lead", "Done", "Includes listener stop order"],
        ["B-04", "Data remediation plan", "Replay / reconcile approach", "Replay failed docs from SFTP archive", "Integration Lead", "Done", "Idempotent process required"],
    ],
    "11_Sign_Off": [
        ["Z-01", "Technical sign-off", "Name + timestamp", "A. Patel — 2026-07-28 22:45 IST", "Tech Lead", "Pending", ""],
        ["Z-02", "Business / ops sign-off", "Name + timestamp", "M. Chen — pending", "Business Owner", "Pending", ""],
        ["Z-03", "Deployment closed / ticket updated", "Change ticket final status", "CHG-2026-01482 → Implemented", "Release Manager", "Pending", "Attach evidence pack"],
    ],
}

TAB_TITLES = {
    "01_Deployment_Info": "Deployment Info",
    "02_Source_Control": "Source Control",
    "03_Inventory": "Inventory",
    "04_Runtime": "Runtime",
    "05_Connections": "Connections",
    "06_Extensions": "Extensions",
    "07_Pre_Deploy": "Pre-Deploy",
    "08_Deploy_Steps": "Deploy Steps",
    "09_Validation": "Validation",
    "10_Rollback": "Rollback",
    "11_Sign_Off": "Sign-Off",
}

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(bold=True, color="FFFFFF", name="Calibri", size=11)
TITLE_FONT = Font(bold=True, name="Calibri", size=14, color="1F4E79")
META_FONT = Font(name="Calibri", size=10, color="666666")
CELL_FONT = Font(name="Calibri", size=10)
THIN = Border(
    left=Side(style="thin", color="B0B0B0"),
    right=Side(style="thin", color="B0B0B0"),
    top=Side(style="thin", color="B0B0B0"),
    bottom=Side(style="thin", color="B0B0B0"),
)
ALT_FILL = PatternFill("solid", fgColor="F2F7FB")
DONE_FILL = PatternFill("solid", fgColor="C6EFCE")
PENDING_FILL = PatternFill("solid", fgColor="FFEB9C")
PROGRESS_FILL = PatternFill("solid", fgColor="BDD7EE")
NA_FILL = PatternFill("solid", fgColor="D9D9D9")

COL_WIDTHS = {
    "A": 10,
    "B": 38,
    "C": 36,
    "D": 48,
    "E": 18,
    "F": 14,
    "G": 36,
}


def status_fill(status: str) -> PatternFill | None:
    return {
        "Done": DONE_FILL,
        "Pending": PENDING_FILL,
        "In Progress": PROGRESS_FILL,
        "N/A": NA_FILL,
    }.get(status)


def style_header_row(ws, row: int, cols: int) -> None:
    for col in range(1, cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN


def write_data_sheet(ws, title: str, rows: list[list[str]]) -> None:
    ws["A1"] = f"Boomi Deployment Checklist — {title}"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:G1")

    ws["A2"] = "Example release: ORDERS-INT-v2.4.1 · CHG-2026-01482 · PROD · 2026-07-28 22:00–23:00 IST"
    ws["A2"].font = META_FONT
    ws.merge_cells("A2:G2")

    ws["A3"] = "Do not store secrets in this sheet. Reference vault paths only."
    ws["A3"].font = Font(name="Calibri", size=10, color="C00000", italic=True)
    ws.merge_cells("A3:G3")

    header_row = 5
    for col, header in enumerate(HEADERS, start=1):
        ws.cell(row=header_row, column=col, value=header)
    style_header_row(ws, header_row, len(HEADERS))
    ws.row_dimensions[header_row].height = 22

    for i, row in enumerate(rows):
        excel_row = header_row + 1 + i
        for col, value in enumerate(row, start=1):
            cell = ws.cell(row=excel_row, column=col, value=value)
            cell.font = CELL_FONT
            cell.border = THIN
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if i % 2 == 1:
                cell.fill = ALT_FILL
        status_cell = ws.cell(row=excel_row, column=6)
        fill = status_fill(str(status_cell.value or ""))
        if fill:
            status_cell.fill = fill
            status_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[excel_row].height = 32

    dv = DataValidation(
        type="list",
        formula1='"Done,In Progress,Pending,N/A"',
        allow_blank=True,
    )
    dv.error = "Select Done, In Progress, Pending, or N/A"
    dv.errorTitle = "Invalid Status"
    last_data_row = header_row + len(rows)
    dv.add(f"F{header_row + 1}:F{max(last_data_row, header_row + 50)}")
    ws.add_data_validation(dv)

    for col_letter, width in COL_WIDTHS.items():
        ws.column_dimensions[col_letter].width = width

    ws.freeze_panes = "A6"
    ws.auto_filter.ref = f"A{header_row}:G{last_data_row}"


def write_overview(ws, workbook_sheets: dict[str, list[list[str]]]) -> None:
    ws["A1"] = "Boomi Deployment Checklist — Overview"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:F1")

    ws["A2"] = (
        "Use one tab per phase. Fill Status on each sheet. "
        "Example values are for ORDERS-INT-v2.4.1 PROD deploy — replace before use."
    )
    ws["A2"].font = META_FONT
    ws.merge_cells("A2:F2")

    ws["A4"] = "Release Snapshot (Example)"
    ws["A4"].font = Font(bold=True, name="Calibri", size=12, color="1F4E79")

    snapshot = [
        ("Change ID", "CHG-2026-01482"),
        ("Package", "ORDERS-INT-v2.4.1"),
        ("Environment", "PROD"),
        ("Deploy Window", "2026-07-28 22:00–23:00 IST"),
        ("Target Runtime", "PROD-Molecule-East"),
        ("Rollback Package", "PKG-ORDERS-240 / rev 40"),
        ("Go / No-Go", "Abort if >5% error rate in 15 min"),
        ("Release Manager", "Jane Doe"),
    ]
    for col, h in enumerate(["Field", "Value"], start=1):
        ws.cell(row=5, column=col, value=h)
    style_header_row(ws, 5, 2)
    for i, (field, value) in enumerate(snapshot):
        r = 6 + i
        ws.cell(row=r, column=1, value=field).font = CELL_FONT
        ws.cell(row=r, column=2, value=value).font = CELL_FONT
        for c in range(1, 3):
            ws.cell(row=r, column=c).border = THIN
            if i % 2 == 1:
                ws.cell(row=r, column=c).fill = ALT_FILL

    ws["A16"] = "Worksheet Index & Progress"
    ws["A16"].font = Font(bold=True, name="Calibri", size=12, color="1F4E79")

    index_headers = ["Tab #", "Worksheet Name", "Phase", "Items", "Done", "Pending / In Progress", "N/A"]
    for col, h in enumerate(index_headers, start=1):
        ws.cell(row=17, column=col, value=h)
    style_header_row(ws, 17, len(index_headers))

    for i, (sheet_name, rows) in enumerate(workbook_sheets.items(), start=1):
        r = 17 + i
        done = sum(1 for row in rows if row[5] == "Done")
        pending = sum(1 for row in rows if row[5] in ("Pending", "In Progress"))
        na = sum(1 for row in rows if row[5] == "N/A")
        values = [i, sheet_name, TAB_TITLES[sheet_name], len(rows), done, pending, na]
        for col, value in enumerate(values, start=1):
            cell = ws.cell(row=r, column=col, value=value)
            cell.font = CELL_FONT
            cell.border = THIN
            cell.alignment = Alignment(vertical="center")
            if i % 2 == 0:
                cell.fill = ALT_FILL

    how_row = 17 + len(workbook_sheets) + 3
    ws.cell(row=how_row, column=1, value="How to use").font = Font(
        bold=True, name="Calibri", size=12, color="1F4E79"
    )
    instructions = [
        "1. Open each numbered tab in order (01 → 11) during the release.",
        "2. Replace Example Value with your real change details.",
        "3. Set Status using the dropdown: Done / In Progress / Pending / N/A.",
        "4. Complete Pre-Deploy before Deploy Steps; complete Validation before Sign-Off.",
        "5. Never paste passwords, tokens, or private keys — store vault path references only.",
        "6. Duplicate this workbook per release and rename with the Change ID.",
    ]
    for j, line in enumerate(instructions):
        ws.cell(row=how_row + 1 + j, column=1, value=line).font = CELL_FONT
        ws.merge_cells(start_row=how_row + 1 + j, start_column=1, end_row=how_row + 1 + j, end_column=7)

    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["C"].width = 18
    ws.column_dimensions["D"].width = 10
    ws.column_dimensions["E"].width = 10
    ws.column_dimensions["F"].width = 22
    ws.column_dimensions["G"].width = 10


def export_json_summary(sheets: dict[str, list[list[str]]], out_path: Path) -> None:
    items: list[dict[str, str]] = []
    for sheet_name, rows in sheets.items():
        phase = TAB_TITLES[sheet_name]
        for row in rows:
            items.append(
                {
                    "id": row[0],
                    "checklist_item": row[1],
                    "required_detail": row[2],
                    "example_value": row[3],
                    "owner": row[4],
                    "status": row[5],
                    "notes": row[6],
                    "phase": phase,
                    "sheet": sheet_name,
                }
            )
    summary = {"items": items, "total": len(items)}
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def generate_checklist_artifacts(repo_root: Path | None = None) -> tuple[Path, Path]:
    """Generate Excel checklist and JSON summary. Returns (xlsx_path, json_path)."""
    root = repo_root or Path(__file__).resolve().parent.parent
    out_dir = root / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    overview = wb.active
    overview.title = "00_Overview"
    write_overview(overview, SHEETS)

    for sheet_name, rows in SHEETS.items():
        ws = wb.create_sheet(sheet_name)
        write_data_sheet(ws, TAB_TITLES[sheet_name], rows)

    xlsx_path = out_dir / "Boomi_Deployment_Checklist.xlsx"
    json_path = out_dir / "checklist_summary.json"
    wb.save(xlsx_path)
    export_json_summary(SHEETS, json_path)
    return xlsx_path, json_path


def main() -> None:
    xlsx_path, json_path = generate_checklist_artifacts()
    from openpyxl import load_workbook

    wb = load_workbook(xlsx_path)
    print(f"Wrote {xlsx_path}")
    print(f"Wrote {json_path}")
    print(f"Sheets: {wb.sheetnames}")


if __name__ == "__main__":
    main()
