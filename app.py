"""Boomi Integration Studio — upgraded POC UI."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from ui.helpers import OUTPUT_DIR, ROOT, SAMPLE_XML, checklist_summary_path, load_checklist_summary
from ui.process_session import (
    get_analysis,
    get_quality,
    has_process_loaded,
    run_full_analysis,
)
from ui.styles import CUSTOM_CSS, SEVERITY_COLORS

from analyze_process_export import analyze_xml_file  # noqa: E402
from boomi_api import BoomiApiError, BoomiConfig, fetch_component_xml, save_component_xml  # noqa: E402
from document_generator import generate_from_overview, generate_from_process, save_document  # noqa: E402
from flow_diagram import (  # noqa: E402
    BOOMI_SHAPE_PALETTE,
    playground_to_mermaid,
    playground_to_pyvis,
)
from generate_boomi_checklist import generate_checklist_artifacts  # noqa: E402
from process_quality_analyzer import load_naming_conventions  # noqa: E402
from validate_deployment_readiness import load_summary, validate  # noqa: E402

load_dotenv(ROOT / ".env")

st.set_page_config(
    page_title="Boomi Integration Studio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ─── Process loader widget (reused) ───────────────────────────────────────────

def render_process_loader(key_prefix: str = "") -> None:
    st.subheader("Load process XML")
    source = st.radio(
        "Source",
        ["Sample process", "Upload XML", "Boomi API"],
        horizontal=True,
        key=f"{key_prefix}src",
    )

    if source == "Sample process":
        if st.button("📂 Load sample Order_Sync_Main", key=f"{key_prefix}sample", type="primary"):
            with st.spinner("Analyzing sample process..."):
                run_full_analysis(SAMPLE_XML, ROOT)
            st.success("Sample process loaded!")
            st.rerun()

    elif source == "Upload XML":
        uploaded = st.file_uploader("Boomi Component XML", type=["xml"], key=f"{key_prefix}upload")
        if uploaded and st.button("🔍 Analyze upload", key=f"{key_prefix}upload_btn", type="primary"):
            tmp = Path(tempfile.gettempdir()) / uploaded.name
            tmp.write_bytes(uploaded.getvalue())
            with st.spinner("Analyzing..."):
                run_full_analysis(tmp, ROOT)
            st.success(f"Loaded: {uploaded.name}")
            st.rerun()

    else:  # Boomi API
        with st.expander("API credentials", expanded=True):
            c1, c2 = st.columns(2)
            account_id = c1.text_input("Account ID", value=os.getenv("BOOMI_ACCOUNT_ID", ""), key=f"{key_prefix}acc")
            api_user = c2.text_input("Email", value=os.getenv("BOOMI_API_USERNAME", ""), key=f"{key_prefix}user")
            api_token = st.text_input("API Token", value=os.getenv("BOOMI_API_TOKEN", ""), type="password", key=f"{key_prefix}tok")
            component_id = st.text_input("Component UUID", key=f"{key_prefix}cid")
        if st.button("📥 Fetch & analyze", key=f"{key_prefix}fetch", type="primary", disabled=not component_id):
            if not all([account_id, api_user, api_token]):
                st.error("Enter Account ID, email, and API token.")
            else:
                config = BoomiConfig(
                    account_id=account_id.strip(),
                    api_username=api_user.strip(),
                    api_token=api_token.strip(),
                    export_dir=ROOT / "exports",
                )
                try:
                    with st.spinner("Fetching from Boomi..."):
                        xml_text = fetch_component_xml(config, component_id.strip())
                        out_path = save_component_xml(config, component_id.strip(), xml_text)
                        run_full_analysis(out_path, ROOT)
                    st.success(f"Fetched: {out_path.name}")
                    st.rerun()
                except BoomiApiError as exc:
                    st.error(str(exc))


def render_process_banner() -> None:
    if not has_process_loaded():
        return
    a = get_analysis()
    q = get_quality()
    if not a or not q:
        return
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Process", a.name)
    c2.metric("Shapes", len(a.shapes))
    c3.metric("Quality score", f"{q.score}/100")
    c4.metric("Critical", q.critical_count, delta_color="inverse")
    c5.metric("Warnings", q.warning_count, delta_color="off")


def score_class(score: int) -> str:
    if score >= 80:
        return "score-good"
    if score >= 60:
        return "score-warn"
    return "score-bad"


# ─── Pages ────────────────────────────────────────────────────────────────────

def page_home() -> None:
    st.markdown('<p class="main-header">Boomi Integration Studio</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">AI-enabled process quality review, flow visualization & documentation</p>',
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Quality checks", "15+")
    c2.metric("Naming rules", "12")
    c3.metric("Boomi standards", "Official")
    c4.metric("Interactive flow", "PyVis")

    st.divider()
    features = [
        ("🔬 Process Studio", "Upload/API → quality checklist → fix recommendations"),
        ("📊 Flow Diagram", "Animated interactive process flow visualization"),
        ("📝 Doc Generator", "Auto or manual overview → comprehensive TDD"),
        ("📐 Naming Standards", "Boomi official naming conventions reference"),
        ("🎨 Flow Playground", "Draw and animate Boomi-style process diagrams"),
        ("📋 Deployment", "Checklist + GO/NO-GO readiness"),
    ]
    cols = st.columns(2)
    for i, (title, desc) in enumerate(features):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.caption(desc)

    st.divider()
    st.subheader("5-minute demo script")
    st.markdown(
        """
        1. **Process Studio** → Load sample → Review quality findings
        2. **Flow Diagram** → Show interactive animated graph
        3. **Doc Generator** → Generate comprehensive document
        4. **Naming Standards** → Show Boomi conventions reference
        5. **Flow Playground** → Build a quick process diagram live
        """
    )


def page_process_studio() -> None:
    st.markdown('<p class="main-header">Process Quality Studio</p>', unsafe_allow_html=True)
    st.markdown("Analyze process XML against Boomi naming standards and best practices.")

    render_process_loader("studio")
    render_process_banner()

    if not has_process_loaded():
        st.info("Load a process above to run quality analysis.")
        return

    q = get_quality()
    a = get_analysis()
    if not q or not a:
        return

    st.divider()

    # Score ring
    col_score, col_breakdown = st.columns([1, 3])
    with col_score:
        cls = score_class(q.score)
        st.markdown(f'<div class="score-ring {cls}">{q.score}</div>', unsafe_allow_html=True)
        st.caption("Quality score")

    with col_breakdown:
        bc1, bc2, bc3 = st.columns(3)
        bc1.metric("🔴 Critical", q.critical_count)
        bc2.metric("🟡 Warnings", q.warning_count)
        bc3.metric("🔵 Info", q.info_count)

    # Filter findings
    categories = sorted({f.category for f in q.findings})
    severities = ["critical", "warning", "info"]
    fcol1, fcol2 = st.columns(2)
    sel_sev = fcol1.multiselect("Filter severity", severities, default=severities)
    sel_cat = fcol2.multiselect("Filter category", categories, default=categories)

    filtered = [f for f in q.findings if f.severity in sel_sev and f.category in sel_cat]

    st.subheader(f"Fix checklist ({len(filtered)} items)")
    if not filtered:
        st.success("No issues in selected filters — great job!")
    else:
        for f in filtered:
            shape_line = f"\n\nShape: **{f.shape_label}** (`{f.shape_name}`)" if f.shape_name else ""
            body = f"**[{f.severity.upper()}] {f.category}** — {f.message}\n\n💡 {f.recommendation}{shape_line}"
            if f.severity == "critical":
                st.error(body)
            elif f.severity == "warning":
                st.warning(body)
            else:
                st.info(body)

    # Table view
    with st.expander("📋 Export findings table"):
        df = pd.DataFrame([f.to_dict() for f in q.findings])
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download CSV",
            df.to_csv(index=False),
            file_name=f"{a.name}_quality_findings.csv",
            mime="text/csv",
        )


def page_flow_diagram() -> None:
    st.markdown('<p class="main-header">Process Flow Diagram</p>', unsafe_allow_html=True)
    st.markdown("Interactive animated visualization of the complete process build.")

    if not has_process_loaded():
        render_process_loader("flow")
        st.info("Load a process to view its flow diagram.")
        return

    render_process_banner()
    a = get_analysis()
    if not a:
        return

    tab1, tab2 = st.tabs(["🌐 Interactive (animated)", "📄 Mermaid export"])

    with tab1:
        pyvis_html = st.session_state.get("process_pyvis")
        pyvis_error = st.session_state.get("process_pyvis_error")

        if not pyvis_html and a:
            if st.button("🔄 Generate interactive diagram", type="primary"):
                try:
                    from flow_diagram import generate_pyvis_html
                    st.session_state["process_pyvis"] = generate_pyvis_html(a)
                    st.session_state.pop("process_pyvis_error", None)
                    st.rerun()
                except Exception as exc:
                    st.session_state["process_pyvis_error"] = str(exc)

        if pyvis_html:
            components.html(pyvis_html, height=680, scrolling=True)
            st.caption("Drag nodes, zoom, and hover for shape details. Physics animation enabled.")
        else:
            st.warning("Interactive diagram not available.")
            if pyvis_error:
                st.code(pyvis_error)
            st.markdown(
                "Install dependencies in the same Python environment running Streamlit:\n\n"
                "```bash\npip install pyvis networkx\n```\n\n"
                "Then click **Generate interactive diagram** above, or reload the process."
            )

    with tab2:
        mermaid = st.session_state.get("process_mermaid", "")
        st.code(mermaid, language="mermaid")
        st.download_button(
            "Download Mermaid",
            mermaid,
            file_name=f"{a.name}_flow.mmd",
            mime="text/plain",
        )


def page_doc_generator() -> None:
    st.markdown('<p class="main-header">Documentation Generator</p>', unsafe_allow_html=True)

    mode = st.radio("Mode", ["From loaded process", "Manual overview"], horizontal=True)

    if mode == "From loaded process":
        if not has_process_loaded():
            render_process_loader("doc")
            st.info("Load a process first.")
            return

        a, q = get_analysis(), get_quality()
        if not a or not q:
            return

        render_process_banner()
        business = st.text_area(
            "Business overview (optional — prepended to auto-generated doc)",
            placeholder="Describe business purpose, SLA, stakeholders...",
            height=100,
        )

        if st.button("📝 Generate comprehensive document", type="primary"):
            doc = generate_from_process(a, q, source_name=Path(st.session_state.get("process_xml_path", "")).name, business_overview=business)
            out = save_document(doc, a.name, ROOT)
            st.session_state["generated_doc"] = doc
            st.success(f"Saved: {out}")

        if "generated_doc" in st.session_state:
            st.markdown(st.session_state["generated_doc"])
            st.download_button(
                "⬇️ Download Markdown",
                st.session_state["generated_doc"],
                file_name=f"{a.name}_comprehensive.md",
                mime="text/markdown",
            )

    else:
        st.markdown("Create documentation from a high-level overview without process XML.")
        c1, c2 = st.columns(2)
        name = c1.text_input("Process name", "Shopify to NetSuite Order Sync")
        systems = c2.text_input("Systems involved", "Shopify, NetSuite, SFTP")
        c3, c4 = st.columns(2)
        trigger = c3.selectbox("Trigger", ["Schedule", "Listener", "Manual", "Event"])
        frequency = c4.text_input("Frequency", "Every 15 minutes")
        overview = st.text_area("Business overview", height=120, placeholder="What does this integration do and why?")
        error_handling = st.text_area("Error handling approach", height=80)
        owner = st.text_input("Owner / team")
        sla = st.text_input("SLA", "Orders synced within 30 minutes")

        if st.button("📝 Generate document", type="primary"):
            doc = generate_from_overview(
                process_name=name,
                business_overview=overview,
                systems_involved=systems,
                trigger_type=trigger,
                frequency=frequency,
                error_handling=error_handling,
                owner=owner,
                sla=sla,
            )
            st.session_state["manual_doc"] = doc

        if "manual_doc" in st.session_state:
            st.markdown(st.session_state["manual_doc"])
            st.download_button("⬇️ Download", st.session_state["manual_doc"], file_name=f"{name.replace(' ', '_')}.md")


def page_naming_standards() -> None:
    st.markdown('<p class="main-header">Boomi Naming Standards</p>', unsafe_allow_html=True)
    st.markdown(
        "Reference from [Boomi Process design and development tips]"
        "(https://help.boomi.com/docs/Atomsphere/Integration/Process%20building/"
        "c-atm-Process_design_and_development_tips_f9c8f5ed-dd9d-48a8-b0e4-47e5d6762c4f)"
    )

    conventions = load_naming_conventions()
    st.caption(f"Source: {conventions.get('source', 'Boomi documentation')}")

    for cat in conventions.get("categories", []):
        with st.expander(f"📌 {cat['title']}", expanded=cat["id"] in ("steps", "process")):
            for rule in cat.get("rules", []):
                st.markdown(f"**{rule.get('id', '')}** — {rule['description']}")
                gc1, gc2 = st.columns(2)
                gc1.success(f"✅ Good: {rule.get('example_good', '—')}")
                gc2.error(f"❌ Avoid: {rule.get('example_bad', '—')}")
                st.divider()

    st.subheader("Quick reference table")
    rows = []
    for cat in conventions.get("categories", []):
        for rule in cat.get("rules", []):
            rows.append(
                {
                    "Category": cat["title"],
                    "Rule ID": rule.get("id", ""),
                    "Applies to": rule.get("applies_to", ""),
                    "Description": rule.get("description", ""),
                    "Good example": rule.get("example_good", ""),
                }
            )
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def page_playground() -> None:
    st.markdown('<p class="main-header">Flow Playground</p>', unsafe_allow_html=True)
    st.markdown("Design Boomi-style process flows interactively — add shapes, connect them, animate.")

    if "pg_nodes" not in st.session_state:
        st.session_state.pg_nodes = [
            {"id": "start_1", "label": "Start - Listener", "type": "start"},
            {"id": "conn_1", "label": "HTTP Get Orders", "type": "connectoraction"},
            {"id": "stop_1", "label": "Stop", "type": "stop"},
        ]
        st.session_state.pg_edges = [
            {"from": "start_1", "to": "conn_1"},
            {"from": "conn_1", "to": "stop_1"},
        ]

    col_build, col_view = st.columns([1, 2])

    with col_build:
        st.subheader("Build")
        shape_types = {label: stype for stype, label in BOOMI_SHAPE_PALETTE}
        selected = st.selectbox("Shape type", list(shape_types.keys()))
        label = st.text_input("Label", "My Step")
        node_id = st.text_input("Node ID", f"node_{len(st.session_state.pg_nodes) + 1}")

        if st.button("➕ Add shape", use_container_width=True):
            st.session_state.pg_nodes.append(
                {"id": node_id, "label": label, "type": shape_types[selected]}
            )
            st.rerun()

        st.divider()
        node_ids = [n["id"] for n in st.session_state.pg_nodes]
        if len(node_ids) >= 2:
            edge_from = st.selectbox("From", node_ids, key="pg_ef")
            edge_to = st.selectbox("To", node_ids, key="pg_et")
            if st.button("🔗 Connect", use_container_width=True):
                st.session_state.pg_edges.append({"from": edge_from, "to": edge_to})
                st.rerun()

        if st.button("🗑️ Clear all", use_container_width=True):
            st.session_state.pg_nodes = []
            st.session_state.pg_edges = []
            st.rerun()

        st.subheader("Shapes")
        for n in st.session_state.pg_nodes:
            st.caption(f"`{n['id']}` — {n['label']} ({n['type']})")

    with col_view:
        st.subheader("Live diagram")
        if st.session_state.pg_nodes:
            try:
                html = playground_to_pyvis(st.session_state.pg_nodes, st.session_state.pg_edges)
                components.html(html, height=620, scrolling=True)
            except Exception as exc:
                st.error(f"Diagram error: {exc}")

            mmd = playground_to_mermaid(st.session_state.pg_nodes, st.session_state.pg_edges)
            with st.expander("Mermaid export"):
                st.code(mmd, language="mermaid")
                st.download_button("Download .mmd", mmd, file_name="playground_flow.mmd")
        else:
            st.info("Add shapes to build your diagram.")


def page_deployment() -> None:
    st.markdown('<p class="main-header">Deployment Toolkit</p>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["📋 Checklist generator", "✅ Readiness review"])

    with tab1:
        if st.button("🚀 Generate deployment checklist", type="primary"):
            generate_checklist_artifacts(ROOT)
            st.success("Checklist generated!")
        summary = load_checklist_summary()
        if summary:
            items = summary.get("items", [])
            m1, m2, m3 = st.columns(3)
            m1.metric("Total", len(items))
            m2.metric("Done", sum(1 for i in items if i.get("status") == "Done"))
            m3.metric("Pending", sum(1 for i in items if i.get("status") in ("Pending", "In Progress")))
            xlsx = OUTPUT_DIR / "Boomi_Deployment_Checklist.xlsx"
            if xlsx.exists():
                st.download_button("⬇️ Download Excel", xlsx.read_bytes(), "Boomi_Deployment_Checklist.xlsx")

    with tab2:
        if not checklist_summary_path().exists():
            st.warning("Generate checklist first.")
            return
        if st.button("🔎 Run GO/NO-GO validation", type="primary"):
            go, blocking, warnings, stats = validate(load_summary(checklist_summary_path()))
            st.session_state["readiness"] = {"go": go, "blocking": blocking, "warnings": warnings, "stats": stats}
        if "readiness" in st.session_state:
            r = st.session_state["readiness"]
            if r["go"]:
                st.markdown('<div class="go-badge">✅ GO</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="nogo-badge">🛑 NO-GO</div>', unsafe_allow_html=True)
            for b in r.get("blocking", []):
                st.error(b)
            for w in r.get("warnings", []):
                st.warning(w)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    with st.sidebar:
        st.markdown('<p class="sidebar-brand">⚡ Integration Studio</p>', unsafe_allow_html=True)
        st.markdown('<p class="sidebar-caption">Boomi + Cursor AI POC</p>', unsafe_allow_html=True)
        page = st.radio(
            "Navigate",
            [
                "🏠 Home",
                "🔬 Process Studio",
                "📊 Flow Diagram",
                "📝 Doc Generator",
                "📐 Naming Standards",
                "🎨 Flow Playground",
                "📋 Deployment",
            ],
            label_visibility="collapsed",
        )
        st.divider()
        if has_process_loaded():
            a = get_analysis()
            st.success(f"Loaded: {a.name if a else '—'}")
        else:
            st.markdown('<p class="sidebar-caption">No process loaded</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="sidebar-caption">[GitHub](https://github.com/Naveen2131/boomi-cursor-ai-poc)</p>',
            unsafe_allow_html=True,
        )

    routes = {
        "🏠 Home": page_home,
        "🔬 Process Studio": page_process_studio,
        "📊 Flow Diagram": page_flow_diagram,
        "📝 Doc Generator": page_doc_generator,
        "📐 Naming Standards": page_naming_standards,
        "🎨 Flow Playground": page_playground,
        "📋 Deployment": page_deployment,
    }
    routes[page]()


if __name__ == "__main__":
    main()
