"""
Home Page — Screen 1
---------------------
Dashboard with status overview, Ollama health check, and processing controls.
"""

import os
import subprocess
import streamlit as st

from app.config import INPUT_DIR, ensure_folders, logger
from app.lens_runner import process_all_images, get_folder_stats
from services.ollama_client import check_health
from services.file_watcher import FolderWatcher
from ui.theme import inject_custom_css
from ui.components import (
    render_main_logo,
    status_card,
    watcher_status,
    success_box,
    warning_box,
    error_box,
)


def render():
    """Render the Home page."""
    inject_custom_css()

    # ---- Header ----
    render_main_logo()
    st.markdown(
        "<h1 style='text-align: center; margin-top: -0.5rem;'>Fabric Label Reader</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align: center; color: #6B7280; margin-bottom: 2rem;'>"
        "Drop images into the input folder and let AkshaLens extract the details."
        "</p>",
        unsafe_allow_html=True,
    )

    # ---- OCR Engine Health Check ----
    from app.config import OCR_BACKEND
    backend = st.session_state.get("ocr_backend_override", OCR_BACKEND).lower()

    if backend == "florence2":
        from services.florence_client import check_health as check_florence
        engine_ok = check_florence()
        engine_name = "Florence-2"
        error_msg = ("The OCR engine (Florence-2 dependencies) are missing.<br/>"
                     "Please install transformers, torch, torchvision, einops, and timm.")
    elif backend == "tesseract":
        from services.tesseract_client import check_health as check_tesseract
        engine_ok = check_tesseract()
        engine_name = "Tesseract"
        error_msg = ("The OCR engine (Tesseract) was not found.<br/>"
                     "Please install Tesseract OCR and set <code>TESSERACT_CMD</code> if it is not on PATH.")
    else:
        from services.ollama_client import check_health as check_ollama
        engine_ok = check_ollama()
        engine_name = "Ollama"
        error_msg = ("The OCR engine (Ollama) is not reachable at <code>localhost:11434</code>.<br/>"
                     "Please start Ollama and ensure a vision model is available.")

    if not engine_ok:
        st.markdown("---")
        error_box(f"OCR Engine not running ({engine_name})")
        st.markdown(
            f"""
            <p style="color: #6B7280; font-size: 0.9rem;">
            {error_msg}
            </p>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🔄 Retry Connection", key="retry_engine"):
            st.rerun()
        return

    # ---- Status Dashboard ----
    st.markdown("---")
    stats = get_folder_stats()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        status_card("📸", stats["input"], "Input Images")
    with c2:
        status_card("⏳", stats["pending"], "Pending Review")
    with c3:
        status_card("✅", stats["reviewed"], "Approved")
    with c4:
        status_card("⚠️", stats["errors"], "Errors")

    st.markdown("<br/>", unsafe_allow_html=True)

    # ---- File Watcher Status ----
    _manage_file_watcher()

    st.markdown("---")

    # ---- Action Buttons ----
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button("📂 Open Input Folder", use_container_width=True, key="open_input"):
            _open_folder(str(INPUT_DIR))

    with col2:
        if st.button(
            "⚡ Process All Images",
            use_container_width=True,
            key="process_all",
            type="primary",
        ):
            _run_batch_processing()

    with col3:
        if st.button("🔄 Refresh", use_container_width=True, key="refresh_home"):
            st.rerun()

    # ---- Processing Log Preview ----
    if stats["total_processed"] > 0:
        st.markdown("---")
        st.markdown("### 📋 Recent Activity")

        from app.config import PROCESSED_JSON_DIR
        import json

        recent_files = sorted(
            PROCESSED_JSON_DIR.glob("*.json"),
            key=lambda f: f.stat().st_mtime,
            reverse=True,
        )[:5]

        for jf in recent_files:
            try:
                data = json.loads(jf.read_text(encoding="utf-8"))
                img_name = data.get("image", jf.stem)
                status = data.get("status", "unknown")
                status_icon = {"pending": "⏳", "reviewed": "✅", "error": "❌"}.get(
                    status, "❓"
                )
                st.markdown(f"{status_icon} **{img_name}** — {status.title()}")
            except Exception:
                pass


def _manage_file_watcher():
    """Start/manage the background file watcher."""
    if "file_watcher" not in st.session_state:
        from app.lens_runner import process_single_image

        def _on_new_image(image_path):
            try:
                process_single_image(image_path)
                logger.info("Auto-processed: %s", image_path)
            except Exception as e:
                logger.error("Auto-processing failed: %s", e)

        watcher = FolderWatcher(_on_new_image)
        watcher.start()
        st.session_state["file_watcher"] = watcher

    fw = st.session_state.get("file_watcher")
    is_active = fw.is_running if fw else False
    watcher_status(is_active)


def _run_batch_processing():
    """Run batch processing with progress feedback."""
    progress_bar = st.progress(0, text="Starting processing...")
    status_text = st.empty()

    def on_progress(current, total, name):
        progress = current / total
        progress_bar.progress(progress, text=f"Processing {current} of {total} images")
        status_text.markdown(f"📸 Current: **{name}**")

    try:
        results = process_all_images(progress_callback=on_progress)
        progress_bar.empty()
        status_text.empty()

        if results:
            success_box(f"Successfully processed {len(results)} images!")
        else:
            warning_box("No new images to process. Drop images in the input folder.")

    except Exception as e:
        progress_bar.empty()
        status_text.empty()
        error_box(str(e))


def _open_folder(path: str):
    """Open a folder in the system file explorer."""
    ensure_folders()
    try:
        os.startfile(path)  # Windows
    except AttributeError:
        subprocess.Popen(["xdg-open", path])  # Linux
    except Exception as e:
        st.error(f"Could not open folder: {e}")
