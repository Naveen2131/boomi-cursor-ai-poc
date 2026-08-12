"""Load and analyze Boomi process XML into session state."""

from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

import ui.helpers  # noqa: F401 — ensures scripts/ on sys.path

from analyze_process_export import ProcessAnalysis, analyze_xml_file
from flow_diagram import generate_mermaid, generate_pyvis_html
from process_quality_analyzer import QualityReport, analyze_xml_quality


def store_process_session(
    analysis: ProcessAnalysis,
    quality: QualityReport,
    xml_path: Path,
    *,
    markdown: str = "",
) -> None:
    st.session_state["process_analysis"] = analysis
    st.session_state["process_quality"] = quality
    st.session_state["process_xml_path"] = str(xml_path)
    st.session_state["process_markdown"] = markdown
    st.session_state["process_mermaid"] = generate_mermaid(analysis)
    try:
        st.session_state["process_pyvis"] = generate_pyvis_html(analysis)
        st.session_state.pop("process_pyvis_error", None)
    except Exception as exc:
        st.session_state["process_pyvis"] = None
        st.session_state["process_pyvis_error"] = str(exc)


def run_full_analysis(xml_path: Path, repo_root: Path) -> None:
    analysis, quality = analyze_xml_quality(xml_path)
    _, _, markdown = analyze_xml_file(xml_path, repo_root)
    store_process_session(analysis, quality, xml_path, markdown=markdown)


def get_uploaded_xml_path(uploaded_file, temp_dir: Path | None = None) -> Path:
    tmp = (temp_dir or Path(tempfile.gettempdir())) / uploaded_file.name
    tmp.write_bytes(uploaded_file.getvalue())
    return tmp


def has_process_loaded() -> bool:
    return "process_analysis" in st.session_state and "process_quality" in st.session_state


def get_analysis() -> ProcessAnalysis | None:
    return st.session_state.get("process_analysis")


def get_quality() -> QualityReport | None:
    return st.session_state.get("process_quality")
