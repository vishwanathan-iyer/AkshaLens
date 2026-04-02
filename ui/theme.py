"""
AkshaLens Theme — CSS Rendering and Styling
---------------------------------------------
Injects custom CSS for the Streamlit UI including confidence visualization,
card layouts, button theming, and overall polish.
"""

import streamlit as st


def inject_custom_css():
    """Inject custom CSS into the Streamlit app."""
    st.markdown(_CUSTOM_CSS, unsafe_allow_html=True)


_CUSTOM_CSS = """
<style>
/* ===== Google Font Import ===== */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ===== Global Overrides ===== */
html, body, [class*="st-"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* ===== Main Container ===== */
.main .block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

/* ===== Header Styling ===== */
h1 {
    font-weight: 700 !important;
    color: #111827 !important;
    letter-spacing: -0.02em;
}

h2, h3 {
    font-weight: 600 !important;
    color: #1F2937 !important;
}

/* ===== Sidebar ===== */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E3A8A 0%, #1E3370 100%);
}

section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3,
section[data-testid="stSidebar"] .stMarkdown label {
    color: #F9FAFB !important;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(255, 255, 255, 0.15);
}

/* ===== Status Cards ===== */
.status-card {
    background: white;
    border-radius: 12px;
    padding: 1.25rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08), 0 1px 2px rgba(0, 0, 0, 0.06);
    border: 1px solid #E5E7EB;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    text-align: center;
}

.status-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.status-card .card-icon {
    font-size: 2rem;
    margin-bottom: 0.5rem;
}

.status-card .card-value {
    font-size: 2rem;
    font-weight: 700;
    color: #111827;
    line-height: 1.2;
}

.status-card .card-label {
    font-size: 0.85rem;
    color: #6B7280;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-top: 0.25rem;
}

/* ===== Confidence Borders ===== */
.confidence-high {
    border-left: 4px solid #10B981 !important;
    padding-left: 12px;
    background: rgba(16, 185, 129, 0.04);
    border-radius: 6px;
    padding: 8px 12px;
    margin-bottom: 4px;
}

.confidence-medium {
    border-left: 4px solid #F59E0B !important;
    padding-left: 12px;
    background: rgba(245, 158, 11, 0.04);
    border-radius: 6px;
    padding: 8px 12px;
    margin-bottom: 4px;
}

.confidence-low {
    border-left: 4px solid #EF4444 !important;
    padding-left: 12px;
    background: rgba(239, 68, 68, 0.06);
    border-radius: 6px;
    padding: 8px 12px;
    margin-bottom: 4px;
    animation: pulse-red 2s infinite;
}

@keyframes pulse-red {
    0%, 100% { background: rgba(239, 68, 68, 0.06); }
    50% { background: rgba(239, 68, 68, 0.12); }
}

/* ===== Confidence Badges ===== */
.badge-high {
    display: inline-block;
    background: #D1FAE5;
    color: #065F46;
    padding: 2px 8px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
}

.badge-medium {
    display: inline-block;
    background: #FEF3C7;
    color: #92400E;
    padding: 2px 8px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
}

.badge-low {
    display: inline-block;
    background: #FEE2E2;
    color: #991B1B;
    padding: 2px 8px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 600;
}

/* ===== Action Buttons ===== */
.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.875rem;
    padding: 0.5rem 1.25rem;
    transition: all 0.2s ease;
    border: none;
}

.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* Approve button style */
div[data-testid="column"]:has(button:contains("Approve")) button,
.approve-btn button {
    background: linear-gradient(135deg, #10B981, #059669) !important;
    color: white !important;
}

/* ===== Review Panel ===== */
.review-card {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
    border: 1px solid #E5E7EB;
    margin-bottom: 1rem;
}

/* ===== Image Preview ===== */
.image-preview {
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #E5E7EB;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

/* ===== Progress Bar ===== */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #F59E0B, #D97706);
    border-radius: 999px;
}

/* ===== Warning Box ===== */
.warning-box {
    background: #FEF3C7;
    border: 1px solid #FCD34D;
    border-radius: 8px;
    padding: 12px 16px;
    color: #92400E;
    font-size: 0.875rem;
    margin: 0.5rem 0;
}

.warning-box .warning-icon {
    margin-right: 8px;
}

/* ===== Error Box ===== */
.error-box {
    background: #FEE2E2;
    border: 1px solid #FCA5A5;
    border-radius: 8px;
    padding: 12px 16px;
    color: #991B1B;
    font-size: 0.875rem;
    margin: 0.5rem 0;
}

/* ===== Success Box ===== */
.success-box {
    background: #D1FAE5;
    border: 1px solid #6EE7B7;
    border-radius: 8px;
    padding: 12px 16px;
    color: #065F46;
    font-size: 0.875rem;
    margin: 0.5rem 0;
}

/* ===== Dividers ===== */
hr {
    border: none;
    border-top: 1px solid #E5E7EB;
    margin: 1.5rem 0;
}

/* ===== Streamlit metric override ===== */
div[data-testid="stMetric"] {
    background: white;
    border-radius: 12px;
    padding: 1rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
    border: 1px solid #E5E7EB;
}

div[data-testid="stMetric"] label {
    color: #6B7280 !important;
    font-weight: 500;
    text-transform: uppercase;
    font-size: 0.75rem;
    letter-spacing: 0.05em;
}

div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: #111827 !important;
    font-weight: 700;
}

/* ===== Expander ===== */
details {
    border-radius: 8px !important;
    border: 1px solid #E5E7EB !important;
}

/* ===== Toast/Notification ===== */
.notification {
    position: fixed;
    top: 20px;
    right: 20px;
    padding: 12px 20px;
    border-radius: 8px;
    z-index: 9999;
    animation: slideIn 0.3s ease;
    font-weight: 500;
}

@keyframes slideIn {
    from { transform: translateX(100%); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
}

/* ===== Logo Container ===== */
.logo-container {
    text-align: center;
    padding: 1rem 0;
}

.logo-container svg {
    max-width: 180px;
}

/* ===== Navigation Pills ===== */
div[data-testid="stSidebarNav"] a {
    border-radius: 8px;
    margin: 2px 8px;
    padding: 8px 16px;
    transition: background 0.2s ease;
}

div[data-testid="stSidebarNav"] a:hover {
    background: rgba(255, 255, 255, 0.1);
}

/* ===== Watcher Status Indicator ===== */
.watcher-active {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #D1FAE5;
    color: #065F46;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
}

.watcher-active::before {
    content: '';
    width: 8px;
    height: 8px;
    background: #10B981;
    border-radius: 50%;
    animation: blink 1.5s infinite;
}

@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
}

.watcher-inactive {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #FEE2E2;
    color: #991B1B;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
}

.watcher-inactive::before {
    content: '';
    width: 8px;
    height: 8px;
    background: #EF4444;
    border-radius: 50%;
}
</style>
"""
