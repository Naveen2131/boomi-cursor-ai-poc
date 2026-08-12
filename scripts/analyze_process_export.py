"""Parse Boomi Component XML exports and generate Markdown documentation."""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

NS = {"bns": "http://api.platform.boomi.com/"}


@dataclass
class ShapeInfo:
    name: str
    shape_type: str
    label: str
    connection_id: str = ""
    map_name: str = ""
    next_shapes: list[str] = field(default_factory=list)
    details: dict[str, str] = field(default_factory=dict)
    x: float = 0.0
    y: float = 0.0


@dataclass
class ProcessAnalysis:
    component_id: str
    name: str
    version: str
    description: str
    folder: str
    shapes: list[ShapeInfo]
    connections: set[str]
    maps: set[str]
    dpps: list[str]


def _text(elem: ET.Element | None, default: str = "") -> str:
    if elem is None or elem.text is None:
        return default
    return elem.text.strip()


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def parse_process_xml(xml_path: Path) -> ProcessAnalysis:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    component_id = root.attrib.get("componentId", "unknown")
    name = root.attrib.get("name", xml_path.stem)
    version = root.attrib.get("version", "?")
    folder = root.attrib.get("folderName", "")

    desc_elem = root.find("bns:description", NS) or root.find("description")
    description = _text(desc_elem, "No description provided.")

    shapes: list[ShapeInfo] = []
    connections: set[str] = set()
    maps: set[str] = set()
    dpps: list[str] = []

    for shape in root.iter():
        if _local_tag(shape.tag) != "shape":
            continue

        shape_type = shape.attrib.get("shapetype", "unknown")
        shape_name = shape.attrib.get("name", "")
        label = shape.attrib.get("userlabel") or shape_name
        x = float(shape.attrib.get("x", 0) or 0)
        y = float(shape.attrib.get("y", 0) or 0)

        info = ShapeInfo(name=shape_name, shape_type=shape_type, label=label, x=x, y=y)

        for dp in shape.findall(".//dragpoint"):
            to_shape = dp.attrib.get("toShape", "")
            if to_shape:
                info.next_shapes.append(to_shape)

        for conn in shape.findall(".//connectionId"):
            cid = _text(conn)
            if cid:
                info.connection_id = cid
                connections.add(cid)

        for map_elem in shape.findall(".//map"):
            map_name = map_elem.attrib.get("mapName", "") or map_elem.attrib.get("mapId", "")
            if map_name:
                info.map_name = map_name
                maps.add(map_name)

        for prop in shape.findall(".//property"):
            prop_name = prop.attrib.get("name", "")
            if prop_name.startswith("DPP_"):
                dpps.append(prop_name)
                info.details[prop_name] = prop.attrib.get("defaultValue", "")

        for action in shape.findall(".//connectoraction"):
            info.details["actionType"] = action.attrib.get("actionType", "")
            info.details["connectorType"] = action.attrib.get("connectorType", "")

        for notify in shape.findall(".//notify"):
            info.details["notify_subject"] = notify.attrib.get("subject", "")

        shapes.append(info)

    return ProcessAnalysis(
        component_id=component_id,
        name=name,
        version=version,
        description=description,
        folder=folder,
        shapes=shapes,
        connections=connections,
        maps=maps,
        dpps=sorted(set(dpps)),
    )


def _flow_lines(analysis: ProcessAnalysis) -> list[str]:
    """Build a simple ordered flow from start shape."""
    by_name = {s.name: s for s in analysis.shapes}
    start = next((s for s in analysis.shapes if s.shape_type == "start"), None)
    if not start:
        return ["(Could not determine start shape)"]

    lines: list[str] = []
    visited: set[str] = set()
    queue = [start.name]

    while queue:
        current_name = queue.pop(0)
        if current_name in visited:
            continue
        visited.add(current_name)
        shape = by_name.get(current_name)
        if not shape:
            continue
        lines.append(f"- **{shape.label}** (`{shape.shape_type}`)")
        for nxt in shape.next_shapes:
            if nxt not in visited:
                queue.append(nxt)

    return lines


def render_markdown(analysis: ProcessAnalysis, source_file: Path) -> str:
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# Process Documentation: {analysis.name}",
        "",
        f"> Auto-generated from `{source_file.name}` — refine with Cursor AI using `prompts/process-documentation.md`",
        "",
        "## Metadata",
        "",
        "| Field | Value |",
        "|-------|-------|",
        f"| Component ID | `{analysis.component_id}` |",
        f"| Version | {analysis.version} |",
        f"| Folder | {analysis.folder or '—'} |",
        f"| Generated | {generated} |",
        "",
        "## Description",
        "",
        analysis.description,
        "",
        "## Summary",
        "",
        f"- **Shapes:** {len(analysis.shapes)}",
        f"- **Connections referenced:** {len(analysis.connections)}",
        f"- **Maps referenced:** {len(analysis.maps)}",
        f"- **Dynamic Process Properties:** {', '.join(analysis.dpps) or '—'}",
        "",
        "## Data Flow (simplified)",
        "",
        *_flow_lines(analysis),
        "",
        "## Shape Inventory",
        "",
        "| # | Label | Type | Connection | Map | Next |",
        "|---|-------|------|------------|-----|------|",
    ]

    for i, shape in enumerate(analysis.shapes, start=1):
        next_str = ", ".join(shape.next_shapes) or "—"
        lines.append(
            f"| {i} | {shape.label} | `{shape.shape_type}` | "
            f"{shape.connection_id or '—'} | {shape.map_name or '—'} | {next_str} |"
        )

    if analysis.connections:
        lines.extend(["", "## Connections", ""])
        for conn in sorted(analysis.connections):
            lines.append(f"- `{conn}`")

    if analysis.maps:
        lines.extend(["", "## Maps", ""])
        for m in sorted(analysis.maps):
            lines.append(f"- `{m}`")

    if analysis.dpps:
        lines.extend(["", "## Dynamic Process Properties", ""])
        for shape in analysis.shapes:
            for k, v in shape.details.items():
                if k.startswith("DPP_"):
                    lines.append(f"- `{k}` = `{v}`")

    lines.extend(
        [
            "",
            "## AI Enhancement Checklist",
            "",
            "- [ ] Add business context and SLA requirements",
            "- [ ] Document error handling and alerting paths",
            "- [ ] Confirm connection names against environment inventory",
            "- [ ] Add rollback and replay procedures",
            "- [ ] Peer review before publishing to wiki",
            "",
        ]
    )

    return "\n".join(lines)


def analyze_xml_file(
    xml_path: Path,
    repo_root: Path | None = None,
    output_path: Path | None = None,
) -> tuple[ProcessAnalysis, Path, str]:
    """Analyze a Boomi XML file. Returns (analysis, output_path, markdown)."""
    if not xml_path.exists():
        raise FileNotFoundError(f"File not found: {xml_path}")

    analysis = parse_process_xml(xml_path)
    root = repo_root or Path(__file__).resolve().parent.parent
    out_dir = root / "output" / "docs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_path or out_dir / f"{analysis.name}.md"
    markdown = render_markdown(analysis, xml_path)
    out_path.write_text(markdown, encoding="utf-8")
    return analysis, out_path, markdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze Boomi process XML export")
    parser.add_argument("xml_file", type=Path, help="Path to Boomi Component XML export")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output Markdown path (default: output/docs/<process_name>.md)",
    )
    args = parser.parse_args()

    analysis, out_path, _ = analyze_xml_file(args.xml_file, output_path=args.output)

    print(f"Wrote {out_path}")
    print(f"  Shapes: {len(analysis.shapes)}")
    print(f"  Connections: {len(analysis.connections)}")
    print(f"  Maps: {len(analysis.maps)}")


if __name__ == "__main__":
    main()
