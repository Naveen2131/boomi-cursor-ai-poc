"""Boomi + Cursor AI — Demo Web UI (Streamlit)."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from ui.helpers import (
    OUTPUT_DIR,
    ROOT,
    SAMPLE_XML,
    checklist_summary_path,
    load_checklist_summary,
)

# Script imports (scripts/ on sys.path via ui.helpers)
from analyze_process_export import analyze_xml_file  # noqa: E402
from boomi_api import (  # noqa: E402
    BoomiApiError,
    BoomiConfig,
    fetch_component_xml,
    save_component_xml,
)
from generate_boomi_checklist import generate_checklist_artifacts  # noqa: E402
from validate_deployment_readiness import load_summary, validate  # noqa: E402

load_dotenv(ROOT / ".env")

st.set_page_config(
    page_title="Boomi + Cursor AI POC",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .main-header { font-size: 2rem; font-weight: 700; color: #1F4E79; margin-bottom: 0.25rem; }
    .sub-header { color: #666; font-size: 1rem; margin-bottom: 1.5rem; }
    .go-badge {
        background: #C6EFCE; color: #006100; padding: 1rem 2rem;
        border-radius: 12px; font-size: 2rem; font-weight: 700; text-align: center;
        border: 2px solid #006100;
    }
    .nogo-badge {
        background: #FFC7CE; color: #9C0006; padding: 1rem 2rem;
        border-radius: 12px; font-size: 2rem; font-weight: 700; text-align: center;
        border: 2px solid #9C0006;
    }
    .metric-card {
        background: #F2F7FB; padding: 1rem; border-radius: 8px;
        border-left: 4px solid #1F4E79;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def page_home() -> None:
    st.markdown('<p class="main-header">AI-Accelerated Boomi Integration Lifecycle</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Boomi + Cursor AI Enablement POC — interactive demo</p>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Deployment phases", "11")
    with col2:
        st.metric("Checklist items", "52")
    with col3:
        st.metric("AI prompt templates", "4")
    with col4:
        st.metric("Manual export needed", "Optional")

    st.divider()

    st.subheader("What you can demo")
    demos = [
        ("📋 Deployment Checklist", "Generate a full 11-phase Excel checklist in seconds."),
        ("📄 Process Documentation", "Upload Boomi XML → auto shape inventory & Markdown doc."),
        ("✅ Readiness Review", "GO / NO-GO validation before PROD deployment."),
        ("🔗 Boomi API (Phase 2)", "Pull process XML directly from your Boomi account."),
    ]
    c1, c2 = st.columns(2)
    for i, (title, desc) in enumerate(demos):
        with c1 if i % 2 == 0 else c2:
            st.info(f"**{title}**\n\n{desc}")

    st.divider()
    st.subheader("Recommended demo flow (5 min)")
    st.markdown(
        """
        1. **Checklist** → Generate → show Excel metrics
        2. **Process Docs** → Load sample XML → show shape table
        3. **Readiness** → Run validation → show **NO-GO** (expected on sample data)
        4. Mention **Cursor AI** prompts in `prompts/` for full documentation
        """
    )


def page_checklist() -> None:
    st.markdown('<p class="main-header">Deployment Checklist Generator</p>', unsafe_allow_html=True)
    st.markdown("Generate a standardized 11-phase Boomi PROD deployment checklist.")

    if st.button("🚀 Generate Checklist", type="primary", use_container_width=True):
        with st.spinner("Generating Excel workbook and JSON summary..."):
            xlsx_path, json_path = generate_checklist_artifacts(ROOT)
            st.session_state["checklist_xlsx"] = str(xlsx_path)
            st.session_state["checklist_json"] = str(json_path)
        st.success("Checklist generated successfully!")

    summary = load_checklist_summary()
    if summary:
        items = summary.get("items", [])
        done = sum(1 for i in items if i.get("status") == "Done")
        pending = sum(1 for i in items if i.get("status") in ("Pending", "In Progress"))
        na = sum(1 for i in items if i.get("status") == "N/A")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total items", len(items))
        m2.metric("Done", done)
        m3.metric("Pending / In Progress", pending)
        m4.metric("N/A", na)

        phase_df = pd.DataFrame(items)
        if not phase_df.empty:
            phase_stats = (
                phase_df.groupby("phase")["status"]
                .value_counts()
                .unstack(fill_value=0)
                .reset_index()
            )
            st.subheader("Progress by phase")
            st.dataframe(phase_stats, use_container_width=True, hide_index=True)

            st.subheader("All checklist items")
            display_cols = ["id", "phase", "checklist_item", "status", "owner"]
            st.dataframe(
                phase_df[display_cols],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "status": st.column_config.SelectboxColumn(
                        "Status",
                        options=["Done", "In Progress", "Pending", "N/A"],
                    )
                },
            )

        xlsx = OUTPUT_DIR / "Boomi_Deployment_Checklist.xlsx"
        if xlsx.exists():
            st.download_button(
                "⬇️ Download Excel Checklist",
                data=xlsx.read_bytes(),
                file_name="Boomi_Deployment_Checklist.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )


def page_process_docs() -> None:
    st.markdown('<p class="main-header">Process Documentation Analyzer</p>', unsafe_allow_html=True)
    st.markdown("Upload a Boomi Component XML export or use the included sample.")

    source = st.radio("XML source", ["Sample process", "Upload file"], horizontal=True)

    xml_path: Path | None = None
    if source == "Sample process":
        if SAMPLE_XML.exists():
            xml_path = SAMPLE_XML
            st.caption(f"Using: `{SAMPLE_XML.name}`")
        else:
            st.error("Sample file not found.")
    else:
        uploaded = st.file_uploader("Boomi process XML", type=["xml"])
        if uploaded:
            tmp = Path(tempfile.gettempdir()) / uploaded.name
            tmp.write_bytes(uploaded.getvalue())
            xml_path = tmp

    if st.button("🔍 Analyze Process", type="primary", disabled=xml_path is None):
        with st.spinner("Parsing XML and generating documentation..."):
            analysis, out_path, markdown = analyze_xml_file(xml_path, ROOT)
            st.session_state["last_analysis"] = {
                "name": analysis.name,
                "version": analysis.version,
                "shapes": len(analysis.shapes),
                "connections": len(analysis.connections),
                "maps": len(analysis.maps),
                "dpps": analysis.dpps,
                "markdown": markdown,
                "out_path": str(out_path),
                "shape_rows": [
                    {
                        "Label": s.label,
                        "Type": s.shape_type,
                        "Connection": s.connection_id or "—",
                        "Map": s.map_name or "—",
                    }
                    for s in analysis.shapes
                ],
            }

    if "last_analysis" in st.session_state:
        a = st.session_state["last_analysis"]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Process", a["name"])
        c2.metric("Shapes", a["shapes"])
        c3.metric("Connections", a["connections"])
        c4.metric("Maps", a["maps"])

        tab1, tab2 = st.tabs(["Shape inventory", "Generated Markdown"])
        with tab1:
            st.dataframe(pd.DataFrame(a["shape_rows"]), use_container_width=True, hide_index=True)
        with tab2:
            st.markdown(a["markdown"])
            st.download_button(
                "⬇️ Download Markdown",
                data=a["markdown"],
                file_name=f"{a['name']}.md",
                mime="text/markdown",
            )

        st.info(
            "**Next step with Cursor AI:** Open `prompts/process-documentation.md`, "
            "attach this XML + Markdown, and generate a full technical design document."
        )


def page_readiness() -> None:
    st.markdown('<p class="main-header">Deployment Readiness Review</p>', unsafe_allow_html=True)
    st.markdown("Validate checklist status and get a GO / NO-GO verdict before PROD.")

    if not checklist_summary_path().exists():
        st.warning("No checklist found. Generate one on the **Checklist** page first.")
        if st.button("Generate checklist now"):
            generate_checklist_artifacts(ROOT)
            st.rerun()
        return

    if st.button("🔎 Run Readiness Validation", type="primary", use_container_width=True):
        summary = load_summary(checklist_summary_path())
        go, blocking, warnings, stats = validate(summary)
        st.session_state["readiness"] = {
            "go": go,
            "blocking": blocking,
            "warnings": warnings,
            "stats": stats,
        }

    if "readiness" in st.session_state:
        r = st.session_state["readiness"]
        if r["go"]:
            st.markdown('<div class="go-badge">✅ GO — Ready for PROD</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="nogo-badge">🛑 NO-GO — Do not deploy</div>', unsafe_allow_html=True)

        for s in r["stats"]:
            st.caption(s)

        if r["blocking"]:
            st.subheader("🚫 Blocking items")
            st.dataframe(
                pd.DataFrame({"Item": r["blocking"]}),
                use_container_width=True,
                hide_index=True,
            )

        if r["warnings"]:
            st.subheader("⚠️ Warnings")
            st.dataframe(
                pd.DataFrame({"Item": r["warnings"]}),
                use_container_width=True,
                hide_index=True,
            )

        st.info(
            "**Enhance with Cursor AI:** Use `prompts/deployment-readiness-review.md` "
            "for detailed risk assessment and deploy sequencing."
        )


def page_boomi_api() -> None:
    st.markdown('<p class="main-header">Boomi Platform API (Phase 2)</p>', unsafe_allow_html=True)
    st.markdown("Fetch component XML directly from your Boomi account.")

    env_configured = all(
        os.getenv(k) for k in ("BOOMI_ACCOUNT_ID", "BOOMI_API_USERNAME", "BOOMI_API_TOKEN")
    )

    with st.expander("API credentials", expanded=not env_configured):
        st.caption("Credentials are used only in this session and are not stored in the UI.")
        account_id = st.text_input(
            "Account ID",
            value=os.getenv("BOOMI_ACCOUNT_ID", ""),
            help="Boomi → Settings → Account Information",
        )
        api_username = st.text_input(
            "API username (email)",
            value=os.getenv("BOOMI_API_USERNAME", ""),
        )
        api_token = st.text_input(
            "API token",
            value=os.getenv("BOOMI_API_TOKEN", ""),
            type="password",
        )
        base_url = st.text_input(
            "API base URL",
            value=os.getenv("BOOMI_API_BASE_URL", "https://api.boomi.com/api/rest/v1"),
        )

    component_id = st.text_input(
        "Component ID (UUID)",
        placeholder="a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        help="From Boomi → Build → Revision History",
    )
    version = st.text_input("Version (optional)", placeholder="e.g. 47")
    auto_analyze = st.checkbox("Analyze after download", value=True)

    if st.button("📥 Fetch from Boomi", type="primary", disabled=not component_id):
        if not all([account_id, api_username, api_token]):
            st.error("Please provide Account ID, username, and API token.")
            return

        config = BoomiConfig(
            account_id=account_id.strip(),
            api_username=api_username.strip(),
            api_token=api_token.strip(),
            base_url=base_url.strip(),
            export_dir=ROOT / "exports",
        )

        with st.spinner("Calling Boomi Platform API..."):
            try:
                xml_text = fetch_component_xml(
                    config,
                    component_id.strip(),
                    version=version.strip() or None,
                )
                out_path = save_component_xml(config, component_id.strip(), xml_text)
                st.success(f"Downloaded: `{out_path.name}`")

                if auto_analyze:
                    analysis, doc_path, markdown = analyze_xml_file(out_path, ROOT)
                    st.session_state["api_fetch"] = {
                        "xml_path": str(out_path),
                        "doc_path": str(doc_path),
                        "name": analysis.name,
                        "shapes": len(analysis.shapes),
                        "markdown": markdown,
                    }
            except BoomiApiError as exc:
                st.error(str(exc))

    if "api_fetch" in st.session_state:
        f = st.session_state["api_fetch"]
        st.metric("Process", f["name"])
        st.metric("Shapes found", f["shapes"])
        with st.expander("Generated documentation"):
            st.markdown(f["markdown"])


def main() -> None:
    with st.sidebar:
        st.markdown("## ⚡ Boomi POC")
        st.title("Navigation")
        page = st.radio(
            "Go to",
            ["Home", "Checklist", "Process Docs", "Readiness", "Boomi API"],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Boomi + Cursor AI POC")
        st.caption("[GitHub](https://github.com/Naveen2131/boomi-cursor-ai-poc)")

    pages = {
        "Home": page_home,
        "Checklist": page_checklist,
        "Process Docs": page_process_docs,
        "Readiness": page_readiness,
        "Boomi API": page_boomi_api,
    }
    pages[page]()


if __name__ == "__main__":
    main()
