"""
AkshaLens Main Application
==========================
Single-page Streamlit workspace for Florence-2 OCR.

Run with: streamlit run app/main.py
"""

import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st

from app.config import FLORENCE_MODEL, ensure_folders, logger
from ui.theme import inject_custom_css

st.set_page_config(
    page_title="AkshaLens - Fabric Label Reader",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ensure_folders()
inject_custom_css()
logger.info("AkshaLens application started.")

if "florence_model_override" not in st.session_state:
    st.session_state["florence_model_override"] = FLORENCE_MODEL

from ui.export_page import render as render_export
from ui.home_page import render as render_home
from ui.review_page import render as render_review

left_pane, right_pane = st.columns([0.75, 4.25], gap="small")
with left_pane:
    render_home(compact=True)
with right_pane:
    render_review(compact=True)

st.markdown("<hr class='top-nav-divider'/>", unsafe_allow_html=True)
render_export(compact=True)
