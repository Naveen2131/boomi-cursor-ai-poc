"""Boomi process quality analyzer — naming, structure, and hygiene checks."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from analyze_process_export import ProcessAnalysis, ShapeInfo, parse_process_xml

SEVERITY_CRITICAL = "critical"
SEVERITY_WARNING = "warning"
SEVERITY_INFO = "info"

GENERIC_LABELS = frozenset(
    {"start", "stop", "map", "connector", "decision", "branch", "shape", "notify", "message"}
)
PLACEHOLDER_PATTERN = re.compile(r"\b(tmp|temp|test|foo|bar|xxx|todo|fixme)\b", re.I)
DEFAULT_SHAPE_NAME = re.compile(r"^shape\d+$", re.I)
NUMERIC_SUFFIX = re.compile(r"\s+\d{1,2}$")


@dataclass
class QualityFinding:
    severity: str
    category: str
    message: str
    recommendation: str
    shape_name: str | None = None
    shape_label: str | None = None
    convention_ref: str | None = None

    def to_dict(self) -> dict:
        return {
            "severity": self.severity,
            "category": self.category,
            "message": self.message,
            "recommendation": self.recommendation,
            "shape_name": self.shape_name,
            "shape_label": self.shape_label,
            "convention_ref": self.convention_ref,
        }


@dataclass
class QualityReport:
    process_name: str
    component_id: str
    version: str
    total_shapes: int
    findings: list[QualityFinding] = field(default_factory=list)
    score: int = 100

    @property
    def critical_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == SEVERITY_CRITICAL)

    @property
    def warning_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == SEVERITY_WARNING)

    @property
    def info_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == SEVERITY_INFO)

    def to_dict(self) -> dict:
        return {
            "process_name": self.process_name,
            "component_id": self.component_id,
            "version": self.version,
            "total_shapes": self.total_shapes,
            "score": self.score,
            "critical_count": self.critical_count,
            "warning_count": self.warning_count,
            "info_count": self.info_count,
            "findings": [f.to_dict() for f in self.findings],
        }


def _build_graph(shapes: list[ShapeInfo]) -> tuple[dict[str, ShapeInfo], dict[str, list[str]], dict[str, int]]:
    by_name = {s.name: s for s in shapes}
    outgoing: dict[str, list[str]] = {s.name: list(s.next_shapes) for s in shapes}
    incoming: dict[str, int] = {s.name: 0 for s in shapes}
    for src, targets in outgoing.items():
        for tgt in targets:
            if tgt in incoming:
                incoming[tgt] += 1
    return by_name, outgoing, incoming


def _reachable_from_start(shapes: list[ShapeInfo]) -> set[str]:
    by_name, outgoing, _ = _build_graph(shapes)
    start = next((s.name for s in shapes if s.shape_type == "start"), None)
    if not start:
        return set()

    visited: set[str] = set()
    queue = [start]
    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        for nxt in outgoing.get(current, []):
            if nxt not in visited:
                queue.append(nxt)
    return visited


def _can_reach_stop(name: str, by_name: dict[str, ShapeInfo], outgoing: dict[str, list[str]]) -> bool:
    if by_name.get(name, ShapeInfo("", "stop", "")).shape_type == "stop":
        return True
    visited: set[str] = set()
    queue = [name]
    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        shape = by_name.get(current)
        if shape and shape.shape_type == "stop":
            return True
        for nxt in outgoing.get(current, []):
            queue.append(nxt)
    return False


def analyze_process_quality(analysis: ProcessAnalysis) -> QualityReport:
    findings: list[QualityFinding] = []
    shapes = analysis.shapes
    by_name, outgoing, incoming = _build_graph(shapes)
    reachable = _reachable_from_start(shapes)

    # --- Process-level naming ---
    if not re.search(r"\(sch-|\(Sub\)|\(Utility\)", analysis.name, re.I):
        if any(s.shape_type == "start" for s in shapes):
            findings.append(
                QualityFinding(
                    severity=SEVERITY_WARNING,
                    category="naming",
                    message=f"Process name '{analysis.name}' has no standard prefix (sch-Main), (Sub), or (Utility).",
                    recommendation="Add a Boomi-standard prefix to clarify process type and runtime behavior.",
                    convention_ref="proc-prefix-schedule",
                )
            )

    if len(analysis.name) < 8 or re.match(r"^(proc|process|main)\d*$", analysis.name, re.I):
        findings.append(
            QualityFinding(
                severity=SEVERITY_WARNING,
                category="naming",
                message=f"Process name '{analysis.name}' is not sufficiently descriptive.",
                recommendation="Use a business-meaningful name such as 'Shopify Order to NetSuite Sync'.",
                convention_ref="proc-descriptive",
            )
        )

    # --- Structure: size ---
    if len(shapes) >= 20:
        findings.append(
            QualityFinding(
                severity=SEVERITY_WARNING,
                category="structure",
                message=f"Process has {len(shapes)} shapes (threshold: 20).",
                recommendation="Break into logical sub-processes grouped by feature or data flow.",
                convention_ref="struct-subprocess-threshold",
            )
        )

    # --- Error handling ---
    has_trycatch = any(s.shape_type in ("catch", "trycatch", "try") for s in shapes)
    connector_shapes = [s for s in shapes if s.shape_type == "connectoraction" or s.details.get("actionType")]
    if connector_shapes and not has_trycatch:
        findings.append(
            QualityFinding(
                severity=SEVERITY_WARNING,
                category="error_handling",
                message="Process has connector steps but no Try/Catch shapes detected.",
                recommendation="Add Try/Catch after critical connectors for better error traceability.",
                convention_ref="err-connector-followup",
            )
        )

    trycatch_shapes = [s for s in shapes if s.shape_type in ("catch", "trycatch", "try")]
    start_shape = next((s for s in shapes if s.shape_type == "start"), None)
    if trycatch_shapes and start_shape:
        for tc in trycatch_shapes:
            if tc.name in reachable and start_shape.name in reachable:
                findings.append(
                    QualityFinding(
                        severity=SEVERITY_INFO,
                        category="error_handling",
                        message="Review Try/Catch placement — avoid wrapping entire schedule main process.",
                        recommendation="Place Try/Catch immediately after specific connector/query steps.",
                        shape_name=tc.name,
                        shape_label=tc.label,
                        convention_ref="err-no-global-trycatch",
                    )
                )
                break

    # --- Per-shape checks ---
    for shape in shapes:
        label = (shape.label or "").strip()
        label_lower = label.lower()

        # Orphan / unreachable
        if shape.name not in reachable and shape.shape_type != "stop":
            findings.append(
                QualityFinding(
                    severity=SEVERITY_CRITICAL,
                    category="unused",
                    message=f"Shape '{label}' ({shape.name}) is not reachable from the Start shape.",
                    recommendation="Remove unused shape or connect it to the main process flow.",
                    shape_name=shape.name,
                    shape_label=label,
                )
            )

        # Dead end (reachable but no path to stop)
        if (
            shape.name in reachable
            and shape.shape_type not in ("stop",)
            and not _can_reach_stop(shape.name, by_name, outgoing)
        ):
            findings.append(
                QualityFinding(
                    severity=SEVERITY_CRITICAL,
                    category="unused",
                    message=f"Shape '{label}' is a dead end — no path to a Stop shape.",
                    recommendation="Connect this branch to a Stop or merge back into the main flow.",
                    shape_name=shape.name,
                    shape_label=label,
                )
            )

        # Disconnected (no incoming except start, no outgoing except stop)
        if shape.shape_type != "start" and incoming.get(shape.name, 0) == 0 and shape.name in reachable:
            findings.append(
                QualityFinding(
                    severity=SEVERITY_CRITICAL,
                    category="unused",
                    message=f"Shape '{label}' has no incoming connections.",
                    recommendation="Wire an upstream shape or remove if obsolete.",
                    shape_name=shape.name,
                    shape_label=label,
                )
            )

        if shape.shape_type != "stop" and not shape.next_shapes and shape.name in reachable:
            findings.append(
                QualityFinding(
                    severity=SEVERITY_WARNING,
                    category="unused",
                    message=f"Shape '{label}' has no outgoing dragpoints.",
                    recommendation="Connect to the next step or a Stop shape.",
                    shape_name=shape.name,
                    shape_label=label,
                )
            )

        # Generic labels
        if label_lower in GENERIC_LABELS or len(label) < 3:
            findings.append(
                QualityFinding(
                    severity=SEVERITY_WARNING,
                    category="naming",
                    message=f"Shape '{shape.name}' uses a generic label: '{label}'.",
                    recommendation="Use a context-specific label, e.g. 'Start - SFTP Order Listener'.",
                    shape_name=shape.name,
                    shape_label=label,
                    convention_ref="step-context-label",
                )
            )

        if DEFAULT_SHAPE_NAME.match(label):
            findings.append(
                QualityFinding(
                    severity=SEVERITY_WARNING,
                    category="naming",
                    message=f"Shape label matches default pattern: '{label}'.",
                    recommendation="Replace with a descriptive business label in Boomi UI.",
                    shape_name=shape.name,
                    shape_label=label,
                    convention_ref="step-context-label",
                )
            )

        if NUMERIC_SUFFIX.search(label):
            findings.append(
                QualityFinding(
                    severity=SEVERITY_INFO,
                    category="naming",
                    message=f"Shape '{label}' uses a numeric suffix.",
                    recommendation="Use descriptive identifiers instead of 'Connector 1', 'Map 2', etc.",
                    shape_name=shape.name,
                    shape_label=label,
                    convention_ref="step-no-numeric-suffix",
                )
            )

        if PLACEHOLDER_PATTERN.search(label):
            findings.append(
                QualityFinding(
                    severity=SEVERITY_WARNING,
                    category="naming",
                    message=f"Shape '{label}' contains placeholder/temporary terminology.",
                    recommendation="Rename before PROD — avoid tmp, test, foo, todo in labels.",
                    shape_name=shape.name,
                    shape_label=label,
                    convention_ref="step-no-jargon",
                )
            )

        # Decision as question
        if shape.shape_type == "decision" and not label.rstrip().endswith("?"):
            findings.append(
                QualityFinding(
                    severity=SEVERITY_WARNING,
                    category="naming",
                    message=f"Decision '{label}' is not phrased as a question.",
                    recommendation="Label decisions as questions, e.g. 'Is SAP Response Successful?'",
                    shape_name=shape.name,
                    shape_label=label,
                    convention_ref="step-decision-question",
                )
            )

        # Map naming
        if shape.map_name:
            if not re.search(r"\bto\b", shape.map_name, re.I) and shape.map_name.lower().startswith("map_"):
                findings.append(
                    QualityFinding(
                        severity=SEVERITY_INFO,
                        category="naming",
                        message=f"Map '{shape.map_name}' does not follow 'Source to Destination' naming.",
                        recommendation="Rename map to describe transformation, e.g. 'Order JSON to SAP IDoc'.",
                        shape_name=shape.name,
                        shape_label=label,
                        convention_ref="map-transformation-desc",
                    )
                )

        # Connector without descriptive label
        if shape.shape_type in ("connectoraction", "start") and shape.details.get("connectorType"):
            if len(label) < 8 or label_lower in GENERIC_LABELS:
                findings.append(
                    QualityFinding(
                        severity=SEVERITY_WARNING,
                        category="naming",
                        message=f"Connector step '{label}' lacks system/method context.",
                        recommendation="Label as '{System} {Action}', e.g. 'SFTP Listen - Inbound Orders'.",
                        shape_name=shape.name,
                        shape_label=label,
                        convention_ref="conn-system-method",
                    )
                )

        # Notify without subject
        if shape.shape_type == "notify" and not shape.details.get("notify_subject"):
            findings.append(
                QualityFinding(
                    severity=SEVERITY_INFO,
                    category="structure",
                    message=f"Notify shape '{label}' has no subject configured.",
                    recommendation="Set a clear notification subject for operations triage.",
                    shape_name=shape.name,
                    shape_label=label,
                )
            )

        # Branch complexity
        if shape.shape_type == "branch" and len(shape.next_shapes) > 2 and len(label) < 10:
            findings.append(
                QualityFinding(
                    severity=SEVERITY_INFO,
                    category="structure",
                    message=f"Branch '{label}' has multiple paths but limited documentation in label.",
                    recommendation="Document branch purpose and each path in the label or description.",
                    shape_name=shape.name,
                    shape_label=label,
                    convention_ref="struct-branch-labels",
                )
            )

    # Deduplicate similar findings per shape+message
    seen: set[tuple] = set()
    unique: list[QualityFinding] = []
    for f in findings:
        key = (f.shape_name, f.category, f.message)
        if key not in seen:
            seen.add(key)
            unique.append(f)

    score = 100
    score -= sum(10 for f in unique if f.severity == SEVERITY_CRITICAL)
    score -= sum(4 for f in unique if f.severity == SEVERITY_WARNING)
    score -= sum(1 for f in unique if f.severity == SEVERITY_INFO)
    score = max(0, min(100, score))

    return QualityReport(
        process_name=analysis.name,
        component_id=analysis.component_id,
        version=analysis.version,
        total_shapes=len(shapes),
        findings=unique,
        score=score,
    )


def analyze_xml_quality(xml_path: Path) -> tuple[ProcessAnalysis, QualityReport]:
    analysis = parse_process_xml(xml_path)
    report = analyze_process_quality(analysis)
    return analysis, report


def load_naming_conventions(data_path: Path | None = None) -> dict:
    path = data_path or Path(__file__).resolve().parent.parent / "data" / "boomi_naming_conventions.json"
    return json.loads(path.read_text(encoding="utf-8"))
