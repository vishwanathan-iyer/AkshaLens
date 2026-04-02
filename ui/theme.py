"""
AkshaLens Theme
---------------
Injects a compact light-theme CSS for the Streamlit UI.
"""

import streamlit as st


def inject_custom_css():
    """Inject custom CSS into the app."""
    st.markdown(_CUSTOM_CSS, unsafe_allow_html=True)


_CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg: #f5f7fb;
    --bg-soft: #eef2f8;
    --panel: #ffffff;
    --panel-soft: #f8fafc;
    --border: #d7deea;
    --text: #18212f;
    --muted: #66758f;
    --accent: #0f766e;
    --accent-2: #2563eb;
    --warn: #d97706;
    --danger: #dc2626;
    --success: #059669;
}

html, body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg);
    color: var(--text);
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"],
[data-testid="stMarkdownContainer"],
[data-testid="stText"],
[data-testid="stHeading"],
[data-testid="stForm"],
[data-testid="stElementContainer"],
[data-testid="stExpander"],
[data-testid="stCheckbox"],
[data-testid="stToggle"],
[data-testid="stSelectbox"],
[data-testid="stTextInput"],
[data-testid="stNumberInput"],
[data-testid="stFileUploader"],
[data-testid="stDataFrame"],
[data-testid="stTable"],
[data-testid="stAlert"],
label,
button,
input,
textarea,
select {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--text);
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at top right, rgba(37, 99, 235, 0.05), transparent 26%),
        radial-gradient(circle at top left, rgba(15, 118, 110, 0.04), transparent 24%),
        var(--bg);
}

.main .block-container {
    max-width: 1650px;
    padding-top: 0.02rem;
    padding-bottom: 0.18rem;
    padding-left: 0.55rem;
    padding-right: 0.55rem;
}

p, span, div, li, strong, em, small {
    color: inherit;
}

h1, h2, h3, h4, p {
    margin-top: 0;
    margin-bottom: 0.03rem;
    color: var(--text);
}

h1 {
    font-weight: 700 !important;
    letter-spacing: -0.02em;
    font-size: 1.35rem !important;
}

h2, h3, h4 {
    font-weight: 600 !important;
}

small, .stCaption, [data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

section[data-testid="stSidebar"] {
    display: none !important;
}

div[data-testid="stHorizontalBlock"] {
    gap: 0.22rem;
}

.app-shell {
    margin-bottom: 0.35rem;
}

.top-nav {
    display: flex;
    align-items: end;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.15rem 0 0.22rem 0;
}

.top-nav-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--text);
}

.top-nav-subtitle {
    font-size: 0.72rem;
    color: var(--muted);
}

.top-nav-divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 0.12rem 0 0.18rem 0;
}

.status-card,
.review-card,
[data-testid="stMetric"] {
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(248, 250, 252, 0.98));
    border-radius: 10px;
    padding: 0.42rem 0.5rem;
    border: 1px solid var(--border);
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
}

.status-card {
    text-align: center;
    min-height: 72px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.status-card .card-icon {
    font-size: 0.95rem;
    margin-bottom: 0.08rem;
    color: var(--accent-2);
    line-height: 1;
}

.status-card .card-value {
    font-size: 0.92rem;
    font-weight: 700;
    color: var(--text);
    line-height: 1.05;
}

.status-card .card-label {
    font-size: 0.58rem;
    color: var(--muted);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.08rem;
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] div {
    color: var(--text) !important;
}

.compact-field-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text);
    line-height: 1.7rem;
    white-space: nowrap;
}

.compact-field-label-top {
    font-size: 0.68rem;
    font-weight: 600;
    color: var(--muted);
    margin-bottom: 0.08rem;
}

.compact-field-badge {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    min-height: 1.7rem;
}

.badge-high,
.badge-medium,
.badge-low {
    display: inline-block;
    padding: 1px 7px;
    border-radius: 9999px;
    font-size: 0.68rem;
    font-weight: 700;
    white-space: nowrap;
}

.badge-high {
    background: rgba(5, 150, 105, 0.12);
    color: #047857;
}

.badge-medium {
    background: rgba(217, 119, 6, 0.12);
    color: #b45309;
}

.badge-low {
    background: rgba(220, 38, 38, 0.12);
    color: #b91c1c;
}

.confidence-high,
.confidence-medium,
.confidence-low {
    border-radius: 6px;
    padding: 0.32rem 0.5rem;
    margin-bottom: 0.18rem;
}

.confidence-high {
    border-left: 3px solid var(--success) !important;
    background: rgba(5, 150, 105, 0.06);
}

.confidence-medium {
    border-left: 3px solid var(--warn) !important;
    background: rgba(217, 119, 6, 0.08);
}

.confidence-low {
    border-left: 3px solid var(--danger) !important;
    background: rgba(220, 38, 38, 0.08);
}

.warning-box,
.error-box,
.success-box {
    border-radius: 8px;
    padding: 0.28rem 0.5rem;
    font-size: 0.74rem;
    margin: 0.1rem 0;
}

.warning-box {
    background: rgba(217, 119, 6, 0.08);
    border: 1px solid rgba(217, 119, 6, 0.2);
    color: #b45309;
}

.warning-box .warning-icon {
    margin-right: 0.35rem;
    font-weight: 700;
}

.error-box {
    background: rgba(220, 38, 38, 0.08);
    border: 1px solid rgba(220, 38, 38, 0.18);
    color: #b91c1c;
}

.success-box {
    background: rgba(5, 150, 105, 0.08);
    border: 1px solid rgba(5, 150, 105, 0.18);
    color: #047857;
}

hr {
    border: none;
    border-top: 1px solid var(--border);
    margin: 0.08rem 0;
}

details {
    background: rgba(255, 255, 255, 0.6);
    border-radius: 8px !important;
    border: 1px solid var(--border) !important;
}

details summary, details summary span {
    color: var(--text) !important;
}

.stCheckbox label,
.stToggle label,
.stRadio label,
.stSelectbox label,
.stTextInput label,
.stNumberInput label,
.stTextArea label,
[data-baseweb="checkbox"] *,
[data-baseweb="radio"] *,
[data-baseweb="select"] * {
    color: var(--text) !important;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(180deg, rgba(255, 255, 255, 1), rgba(244, 247, 252, 1));
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.72rem;
    padding: 0.22rem 0.5rem;
    min-height: 1.65rem;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: rgba(37, 99, 235, 0.45);
    color: var(--text);
}

.stTextInput input,
.stNumberInput input,
.stSelectbox [data-baseweb="select"] > div,
.stTextArea textarea {
    background: rgba(255, 255, 255, 0.95) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    min-height: 1.72rem;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: var(--muted) !important;
}

.stSelectbox [data-baseweb="select"] {
    background: rgba(255, 255, 255, 0.95) !important;
    border-radius: 8px;
}

.stTextInput, .stNumberInput, .stSelectbox, .stTextArea {
    margin-bottom: 0.01rem;
}

[data-baseweb="select"] svg,
[data-baseweb="select"] span,
.stMarkdown,
.stMarkdown p,
.stMarkdown div,
.stMarkdown span,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] * {
    color: inherit !important;
}

[data-testid="stImage"] {
    text-align: center;
}

div[data-testid="stImage"] img {
    border-radius: 10px;
    border: 1px solid var(--border);
    max-height: 48vh;
    object-fit: contain;
    background: white;
}

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
    color: var(--text) !important;
    background: rgba(255, 255, 255, 0.96) !important;
}

[data-testid="stDataFrame"] *,
[data-testid="stTable"] *,
table, thead, tbody, tr, td, th {
    color: var(--text) !important;
    background: transparent !important;
}

[data-testid="stInfo"],
[data-testid="stSuccess"],
[data-testid="stWarning"],
[data-testid="stError"] {
    color: var(--text) !important;
}

.streamlit-expanderContent {
    padding-top: 0.12rem;
}

[data-testid="stVerticalBlock"] > div:has(> [data-testid="stMarkdownContainer"]) {
    margin-bottom: 0.02rem;
}

.stButton, .stDownloadButton {
    margin-top: 0 !important;
    margin-bottom: 0 !important;
}

.stCaption {
    line-height: 1.15 !important;
}

[data-testid="stAppViewBlockContainer"] {
    padding-top: 0 !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.activity-item {
    display: flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.18rem 0.3rem;
    border: 1px solid var(--border);
    border-radius: 7px;
    background: rgba(255,255,255,0.72);
    font-size: 0.68rem;
    margin-bottom: 0.14rem;
}

.activity-dot {
    width: 7px;
    height: 7px;
    border-radius: 999px;
    background: var(--accent-2);
    flex: 0 0 auto;
}
</style>
"""
