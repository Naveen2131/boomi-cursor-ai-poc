"""Generate interactive and static flow diagrams from Boomi process analysis."""

from __future__ import annotations

import html
import re
from pathlib import Path

from analyze_process_export import ProcessAnalysis, ShapeInfo

SHAPE_COLORS = {
    "start": "#22c55e",
    "stop": "#ef4444",
    "decision": "#f59e0b",
    "branch": "#8b5cf6",
    "map": "#3b82f6",
    "connectoraction": "#06b6d4",
    "documentproperties": "#64748b",
    "notify": "#ec4899",
    "processcall": "#14b8a6",
    "catch": "#f97316",
    "trycatch": "#f97316",
    "try": "#f97316",
}

SHAPE_ICONS = {
    "start": "▶",
    "stop": "■",
    "decision": "◇",
    "branch": "⑂",
    "map": "⇄",
    "connectoraction": "⚡",
    "documentproperties": "📋",
    "notify": "✉",
    "processcall": "↪",
}

BOOMI_SHAPE_PALETTE = [
    ("start", "Start / Listener"),
    ("connectoraction", "Connector"),
    ("map", "Map"),
    ("decision", "Decision"),
    ("branch", "Branch"),
    ("documentproperties", "Document Properties"),
    ("notify", "Notify"),
    ("processcall", "Process Call"),
    ("catch", "Try/Catch"),
    ("stop", "Stop"),
]


def _safe_id(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "_", name)


def _sanitize_label(text: str) -> str:
    return text.replace(chr(34), chr(39))


def _node_label(shape: ShapeInfo) -> str:
    icon = SHAPE_ICONS.get(shape.shape_type, "●")
    label = _sanitize_label(shape.label)[:40]
    return f"{icon} {label}"


def generate_mermaid(analysis: ProcessAnalysis) -> str:
    """Generate Mermaid flowchart syntax from process analysis."""
    lines = ["flowchart LR"]
    by_name = {s.name: s for s in analysis.shapes}

    for shape in analysis.shapes:
        node_id = _safe_id(shape.name)
        label = _node_label(shape).replace("[", "(").replace("]", ")")
        stype = shape.shape_type

        if stype in ("start", "stop"):
            lines.append(f'    {node_id}(["{label}"])')
        elif stype == "decision":
            lines.append(f'    {node_id}{{"{label}"}}')
        else:
            lines.append(f'    {node_id}["{label}"]')

    for shape in analysis.shapes:
        src = _safe_id(shape.name)
        for tgt in shape.next_shapes:
            if tgt in by_name:
                lines.append(f"    {src} --> {_safe_id(tgt)}")

    for shape in analysis.shapes:
        nid = _safe_id(shape.name)
        if shape.shape_type == "start":
            lines.append(f"    class {nid} startStyle")
        elif shape.shape_type == "stop":
            lines.append(f"    class {nid} stopStyle")
        elif shape.shape_type == "decision":
            lines.append(f"    class {nid} decisionStyle")

    lines.extend(
        [
            "    classDef startStyle fill:#22c55e,color:#fff",
            "    classDef stopStyle fill:#ef4444,color:#fff",
            "    classDef decisionStyle fill:#f59e0b,color:#000",
        ]
    )
    return "\n".join(lines)


def _pyvis_available() -> tuple[bool, str]:
    try:
        import pyvis  # noqa: F401
        import networkx  # noqa: F401
        return True, ""
    except ImportError as exc:
        return False, str(exc)


def generate_pyvis_html(analysis: ProcessAnalysis, height: str = "650px") -> str:
    """Generate interactive PyVis network HTML for Streamlit embedding."""
    ok, err = _pyvis_available()
    if not ok:
        raise ImportError(
            f"pyvis/networkx not installed ({err}). Run: pip install pyvis networkx"
        )

    from pyvis.network import Network

    net = Network(
        height=height,
        width="100%",
        directed=True,
        bgcolor="#0f172a",
        font_color="#e2e8f0",
        notebook=False,
    )
    net.set_options(
        """
    {
      "physics": {
        "enabled": true,
        "stabilization": { "iterations": 150 },
        "barnesHut": { "gravitationalConstant": -8000, "springLength": 120 }
      },
      "interaction": { "hover": true, "navigationButtons": true, "keyboard": true },
      "edges": {
        "arrows": { "to": { "enabled": true, "scaleFactor": 0.8 } },
        "color": { "color": "#64748b", "highlight": "#38bdf8" },
        "smooth": { "type": "dynamic" }
      }
    }
    """
    )

    for shape in analysis.shapes:
        color = SHAPE_COLORS.get(shape.shape_type, "#94a3b8")
        size = 28 if shape.shape_type in ("start", "stop", "decision") else 22
        title = (
            f"<b>{html.escape(shape.label)}</b><br>"
            f"Type: {html.escape(shape.shape_type)}<br>"
            f"ID: {html.escape(shape.name)}"
        )
        if shape.map_name:
            title += f"<br>Map: {html.escape(shape.map_name)}"
        if shape.connection_id:
            title += f"<br>Connection: {html.escape(shape.connection_id)}"

        has_coords = shape.x != 0.0 or shape.y != 0.0
        node_kwargs: dict = {
            "label": _node_label(shape),
            "title": title,
            "color": color,
            "size": size,
        }
        if has_coords:
            node_kwargs["x"] = shape.x
            node_kwargs["y"] = shape.y
            node_kwargs["physics"] = False

        net.add_node(shape.name, **node_kwargs)

    for shape in analysis.shapes:
        for tgt in shape.next_shapes:
            net.add_edge(shape.name, tgt, width=2)

    return net.generate_html(notebook=False)


def playground_to_mermaid(nodes: list[dict], edges: list[dict]) -> str:
    """Convert playground session state to Mermaid."""
    lines = ["flowchart TD"]
    for node in nodes:
        nid = _safe_id(node["id"])
        label = _sanitize_label(node["label"])
        stype = node.get("type", "connectoraction")
        if stype in ("start", "stop"):
            lines.append(f'    {nid}(["{label}"])')
        elif stype == "decision":
            lines.append(f'    {nid}{{"{label}"}}')
        else:
            lines.append(f'    {nid}["{label}"]')
    for edge in edges:
        lines.append(f"    {_safe_id(edge['from'])} --> {_safe_id(edge['to'])}")
    return "\n".join(lines)


def playground_to_pyvis(nodes: list[dict], edges: list[dict]) -> str:
    """Render playground diagram as PyVis HTML."""
    ok, err = _pyvis_available()
    if not ok:
        raise ImportError(f"pyvis not installed: {err}")

    from pyvis.network import Network

    net = Network(
        height="600px", width="100%", directed=True,
        bgcolor="#1e293b", font_color="#f8fafc", notebook=False,
    )
    net.set_options(
        '{"physics":{"enabled":true,"stabilization":{"iterations":100}},'
        '"edges":{"arrows":{"to":{"enabled":true}},"smooth":{"type":"continuous"}}}'
    )
    for node in nodes:
        color = SHAPE_COLORS.get(node.get("type", ""), "#94a3b8")
        net.add_node(node["id"], label=node["label"], color=color, size=24)
    for edge in edges:
        net.add_edge(edge["from"], edge["to"])
    return net.generate_html(notebook=False)
