"""Shared helpers for the Streamlit UI."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

OUTPUT_DIR = ROOT / "output"
DOCS_DIR = OUTPUT_DIR / "docs"
SAMPLE_XML = ROOT / "samples" / "process-export" / "Order_Sync_Main__process.xml"


def checklist_summary_path() -> Path:
    return OUTPUT_DIR / "checklist_summary.json"


def load_checklist_summary() -> dict | None:
    path = checklist_summary_path()
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
