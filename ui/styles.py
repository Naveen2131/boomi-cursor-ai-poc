"""Streamlit UI styles and theme — contrast-safe interactive states."""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ═══════════════════════════════════════════════════════════════════════════
   CONTRAST SAFETY — never white bg + white text on interactive components
   ═══════════════════════════════════════════════════════════════════════════ */

/* ── Radio buttons (sidebar nav + main-area Source selector) ─────────────── */
div[data-testid="stRadio"] label,
div[data-testid="stRadio"] label > div,
div[data-testid="stRadio"] [data-baseweb="radio"],
div[data-testid="stRadio"] [data-baseweb="radio"] > div {
    background: transparent !important;
    background-color: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 0.35rem 0.6rem !important;
    margin: 0.1rem 0 !important;
    cursor: pointer !important;
    transition: background 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease !important;
}

/* Default text — all descendants */
div[data-testid="stRadio"] label,
div[data-testid="stRadio"] label span,
div[data-testid="stRadio"] label p,
div[data-testid="stRadio"] label div,
div[data-testid="stRadio"] label [data-testid="stMarkdownContainer"],
div[data-testid="stRadio"] label [data-testid="stMarkdownContainer"] p {
    color: #cbd5e1 !important;
    -webkit-text-fill-color: #cbd5e1 !important;
}

/* Hover */
div[data-testid="stRadio"] label:hover {
    background: rgba(56, 189, 248, 0.1) !important;
    border-color: rgba(56, 189, 248, 0.3) !important;
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.1) !important;
}
div[data-testid="stRadio"] label:hover,
div[data-testid="stRadio"] label:hover span,
div[data-testid="stRadio"] label:hover p,
div[data-testid="stRadio"] label:hover div,
div[data-testid="stRadio"] label:hover [data-testid="stMarkdownContainer"] p {
    color: #f1f5f9 !important;
    -webkit-text-fill-color: #f1f5f9 !important;
}
div[data-testid="stRadio"] label:hover > div,
div[data-testid="stRadio"] label:hover [data-baseweb="radio"] {
    background: transparent !important;
    background-color: transparent !important;
}

/* Checked / selected / focus / focus-visible / active */
div[data-testid="stRadio"] label:has(input:checked),
div[data-testid="stRadio"] label:has(input:focus),
div[data-testid="stRadio"] label:has(input:focus-visible),
div[data-testid="stRadio"] label:has(input:active) {
    background: rgba(56, 189, 248, 0.14) !important;
    background-color: rgba(56, 189, 248, 0.14) !important;
    border-color: rgba(56, 189, 248, 0.55) !important;
    box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.35), 0 0 16px rgba(56, 189, 248, 0.18) !important;
    animation: nav-pulse 2.4s ease-in-out infinite !important;
}

/* Text on selected — cyan, never white */
div[data-testid="stRadio"] label:has(input:checked),
div[data-testid="stRadio"] label:has(input:checked) span,
div[data-testid="stRadio"] label:has(input:checked) p,
div[data-testid="stRadio"] label:has(input:checked) div,
div[data-testid="stRadio"] label:has(input:checked) [data-testid="stMarkdownContainer"],
div[data-testid="stRadio"] label:has(input:checked) [data-testid="stMarkdownContainer"] p,
div[data-testid="stRadio"] label:has(input:focus) span,
div[data-testid="stRadio"] label:has(input:focus-visible) span {
    color: #7dd3fc !important;
    -webkit-text-fill-color: #7dd3fc !important;
    font-weight: 600 !important;
}

/* Inner wrappers MUST stay transparent when selected (Streamlit paints white here) */
div[data-testid="stRadio"] label:has(input:checked) > div,
div[data-testid="stRadio"] label:has(input:checked) > div > div,
div[data-testid="stRadio"] label:has(input:checked) [data-baseweb="radio"],
div[data-testid="stRadio"] label:has(input:checked) [data-baseweb="radio"] > div,
div[data-testid="stRadio"] label:has(input:focus) > div,
div[data-testid="stRadio"] label:has(input:focus-visible) > div {
    background: transparent !important;
    background-color: transparent !important;
}

@keyframes nav-pulse {
    0%, 100% { box-shadow: 0 0 0 1px rgba(56,189,248,0.35), 0 0 12px rgba(56,189,248,0.12); }
    50%      { box-shadow: 0 0 0 1px rgba(56,189,248,0.6),  0 0 20px rgba(56,189,248,0.28); }
}

div[data-testid="stRadio"] > div[role="radiogroup"] {
    gap: 0.4rem !important;
}

/* ── Tabs ────────────────────────────────────────────────────────────────── */
button[data-baseweb="tab"] {
    background: transparent !important;
    background-color: transparent !important;
    color: #94a3b8 !important;
    border-radius: 8px 8px 0 0 !important;
    transition: color 0.2s, background 0.2s !important;
}
button[data-baseweb="tab"]:hover {
    background: rgba(56, 189, 248, 0.08) !important;
    color: #e2e8f0 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    background: rgba(56, 189, 248, 0.12) !important;
    color: #7dd3fc !important;
    border-bottom: 2px solid #38bdf8 !important;
}
button[data-baseweb="tab"]:focus,
button[data-baseweb="tab"]:focus-visible {
    outline: 2px solid rgba(56, 189, 248, 0.5) !important;
    color: #7dd3fc !important;
}

/* ── Buttons ─────────────────────────────────────────────────────────────── */
.stButton > button {
    border-radius: 8px !important;
    transition: background 0.2s, box-shadow 0.2s, color 0.2s !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: 1px solid #1d4ed8 !important;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[kind="primary"]:focus,
.stButton > button[kind="primary"]:focus-visible {
    background-color: #1d4ed8 !important;
    color: #ffffff !important;
    box-shadow: 0 0 14px rgba(37, 99, 235, 0.4) !important;
}
.stButton > button[kind="secondary"],
.stButton > button[data-testid="baseButton-secondary"] {
    background-color: transparent !important;
    color: #7dd3fc !important;
    border: 1px solid rgba(56, 189, 248, 0.45) !important;
}
.stButton > button[kind="secondary"]:hover,
.stButton > button[kind="secondary"]:focus {
    background-color: rgba(56, 189, 248, 0.12) !important;
    color: #bae6fd !important;
}

/* Download button */
.stDownloadButton > button {
    background-color: transparent !important;
    color: #7dd3fc !important;
    border: 1px solid rgba(56, 189, 248, 0.35) !important;
    border-radius: 8px !important;
}
.stDownloadButton > button:hover {
    background-color: rgba(56, 189, 248, 0.1) !important;
    color: #bae6fd !important;
}

/* ── Select / multiselect ────────────────────────────────────────────────── */
div[data-baseweb="select"] > div,
div[data-baseweb="select"] input {
    background-color: #1e293b !important;
    color: #e2e8f0 !important;
    border-color: #334155 !important;
}
div[data-baseweb="popover"] li {
    background-color: #1e293b !important;
    color: #e2e8f0 !important;
}
div[data-baseweb="popover"] li:hover,
div[data-baseweb="popover"] li[aria-selected="true"] {
    background-color: rgba(56, 189, 248, 0.15) !important;
    color: #7dd3fc !important;
}

/* ── Text inputs ─────────────────────────────────────────────────────────── */
.stTextInput input,
.stTextArea textarea {
    background-color: #1e293b !important;
    color: #e2e8f0 !important;
    border-color: #334155 !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 1px #38bdf8 !important;
    color: #f8fafc !important;
}

/* ── Expanders ─────────────────────────────────────────────────────────────── */
details summary {
    color: #e2e8f0 !important;
}
details[open] summary {
    color: #7dd3fc !important;
}

/* ── Alerts (error/warning/info/success) — always readable ─────────────────── */
div[data-testid="stAlert"] {
    color: inherit !important;
}
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div {
    color: inherit !important;
}

/* ── Sidebar ──────────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] > div {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
}
section[data-testid="stSidebar"] .sidebar-brand {
    color: #f8fafc !important;
    font-size: 1.25rem;
    font-weight: 700;
}
section[data-testid="stSidebar"] .sidebar-caption {
    color: #94a3b8 !important;
    font-size: 0.85rem;
}
section[data-testid="stSidebar"] [data-testid="stMarkdown"] a {
    color: #38bdf8 !important;
}

/* ── Main content headers ────────────────────────────────────────────────── */
.main-header {
    font-size: 2rem;
    font-weight: 700;
    color: #38bdf8 !important;
    -webkit-text-fill-color: #38bdf8 !important;
    margin-bottom: 0.25rem;
}
.sub-header {
    color: #94a3b8 !important;
    font-size: 1rem;
    margin-bottom: 1.5rem;
}

/* ── Score ring ──────────────────────────────────────────────────────────── */
.score-ring {
    font-size: 3rem;
    font-weight: 800;
    text-align: center;
    padding: 1.5rem;
    border-radius: 50%;
    width: 120px;
    height: 120px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: auto;
}
.score-good { background: linear-gradient(135deg, #22c55e, #16a34a) !important; color: #ffffff !important; }
.score-warn { background: linear-gradient(135deg, #f59e0b, #d97706) !important; color: #ffffff !important; }
.score-bad  { background: linear-gradient(135deg, #ef4444, #dc2626) !important; color: #ffffff !important; }

/* ── GO / NO-GO badges ─────────────────────────────────────────────────────── */
.go-badge {
    background: linear-gradient(135deg, #C6EFCE, #a7f3d0) !important;
    color: #006100 !important;
    padding: 1.25rem 2rem;
    border-radius: 16px;
    font-size: 2rem;
    font-weight: 700;
    text-align: center;
    border: 2px solid #006100;
}
.nogo-badge {
    background: linear-gradient(135deg, #FFC7CE, #fecaca) !important;
    color: #9C0006 !important;
    padding: 1.25rem 2rem;
    border-radius: 16px;
    font-size: 2rem;
    font-weight: 700;
    text-align: center;
    border: 2px solid #9C0006;
}

/* ── Bordered containers (home feature tiles) ──────────────────────────────── */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #334155 !important;
    background-color: #1e293b !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] p,
div[data-testid="stVerticalBlockBorderWrapper"] span,
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p {
    color: #e2e8f0 !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] p {
    color: #94a3b8 !important;
}
</style>
"""

SEVERITY_COLORS = {"critical": "#ef4444", "warning": "#f59e0b", "info": "#3b82f6"}
