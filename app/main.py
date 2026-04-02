"""
AkshaLens — Main Application Entry Point
==========================================
Streamlit multi-page app with sidebar navigation.

Run with: streamlit run app/main.py
"""

import sys
from pathlib import Path

# Ensure project root is on the Python path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st
import json
from app.config import (
    ensure_folders,
    OLLAMA_MODEL,
    FLORENCE_MODEL,
    OCR_BACKEND,
    TEMPLATES_DIR,
    TESSERACT_LANG,
    logger,
)
from ui.theme import inject_custom_css
from ui.components import render_sidebar_logo


# ---------------------------------------------------------------------------
# Page Configuration (must be the first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AkshaLens — Fabric Label Reader",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
ensure_folders()
inject_custom_css()
logger.info("AkshaLens application started.")


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
render_sidebar_logo()
st.sidebar.markdown("---")

# ---------------------------------------------------------------------------
# Navigation via radio buttons (most compatible approach)
# ---------------------------------------------------------------------------
page_selection = st.sidebar.radio(
    "Navigate",
    options=["🏠 Home", "🔍 Review", "📊 Export"],
    label_visibility="collapsed",
    key="nav_page",
)

# ---------------------------------------------------------------------------
# Advanced Settings (Sidebar — Collapsible)
# ---------------------------------------------------------------------------
st.sidebar.markdown("---")
with st.sidebar.expander("⚙️ Advanced Settings", expanded=False):
    st.markdown("##### Backend Selection")
    
    # Initialize session state if not present
    if "ocr_backend_override" not in st.session_state:
        st.session_state["ocr_backend_override"] = OCR_BACKEND

    backend_options = ["Ollama", "Florence2", "Tesseract"]
    backend_defaults = {"ollama": 0, "florence2": 1, "tesseract": 2}
    default_idx = backend_defaults.get(OCR_BACKEND.lower(), 1)

    selected_backend = st.selectbox(
        "OCR Engine",
        options=backend_options,
        index=default_idx,
    )
    st.session_state["ocr_backend_override"] = selected_backend.lower()

    if selected_backend == "Ollama":
        model_name = st.text_input(
            "Ollama Model",
            value=OLLAMA_MODEL,
            key="ollama_model_setting",
            help="Name of the Ollama vision model to use.",
        )
        if model_name:
            st.session_state["ollama_model_override"] = model_name
    elif selected_backend == "Florence2":
        model_name = st.text_input(
            "Florence-2 Model",
            value=FLORENCE_MODEL,
            key="florence_model_setting",
            help="Name or path of the Florence-2 model.",
        )
        if model_name:
            st.session_state["florence_model_override"] = model_name
    else:
        model_name = st.text_input(
            "Tesseract Language",
            value=TESSERACT_LANG,
            key="tesseract_lang_setting",
            help="Tesseract language packs to use, e.g. eng or eng+chi_sim.",
        )
        if model_name:
            st.session_state["tesseract_lang_override"] = model_name
    st.markdown("##### Supplier Templates")
    templates = list(TEMPLATES_DIR.glob("*.json")) if TEMPLATES_DIR.exists() else []
    if templates:
        template_names = ["Default"] + [t.stem for t in templates]
        selected_template = st.selectbox(
            "Active Template",
            options=template_names,
            key="active_template",
        )
        if selected_template != "Default":
            template_path = TEMPLATES_DIR / f"{selected_template}.json"
            if template_path.exists():
                st.json(json.loads(template_path.read_text(encoding="utf-8")))
    else:
        st.markdown(
            '<p style="color: rgba(255,255,255,0.6); font-size: 0.85rem;">'
            'No templates found. Add JSON files to the templates/ folder.</p>',
            unsafe_allow_html=True,
        )

    st.markdown("##### Custom Prompt")
    custom_prompt = st.text_area(
        "Custom OCR prompt (leave empty for default)",
        value="",
        height=100,
        key="custom_prompt_setting",
    )

    # Save overrides to session state
    if model_name and selected_backend == "Ollama":
        st.session_state["ollama_model_override"] = model_name
    elif model_name and selected_backend == "Florence2":
        st.session_state["florence_model_override"] = model_name
    elif model_name and selected_backend == "Tesseract":
        st.session_state["tesseract_lang_override"] = model_name
    if custom_prompt.strip():
        st.session_state["custom_prompt_override"] = custom_prompt.strip()

# ---------------------------------------------------------------------------
# Sidebar Footer
# ---------------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.markdown(
    '<p style="text-align: center; font-size: 0.75rem; color: rgba(255,255,255,0.5);">'
    'AkshaLens v1.0<br/>Fabric Label Intelligence</p>',
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Render Selected Page
# ---------------------------------------------------------------------------
if page_selection == "🏠 Home":
    from ui.home_page import render
    render()
elif page_selection == "🔍 Review":
    from ui.review_page import render
    render()
elif page_selection == "📊 Export":
    from ui.export_page import render
    render()
