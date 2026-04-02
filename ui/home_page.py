"""
Home Page
---------
Dashboard with Florence-2 health checks and processing controls.
"""

import json
import os
import subprocess

import streamlit as st

from app.config import INPUT_DIR, PROCESSED_JSON_DIR, ensure_folders, logger
from app.lens_runner import get_folder_stats, process_all_images
from services.florence_client import check_health
from ui.components import (
    error_box,
    render_main_logo,
    status_card,
    success_box,
    warning_box,
)
from ui.theme import inject_custom_css


def render(compact: bool = False):
    """Render the Home page."""
    inject_custom_css()

    if not compact:
        render_main_logo()
        st.markdown(
            "<h1 style='text-align: center; margin-top: -0.25rem;'>Fabric Label Reader</h1>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p style='text-align: center; color: #6B7280; margin-bottom: 1rem;'>"
            "Drop images into the input folder and let AkshaLens extract the details with Florence-2."
            "</p>",
            unsafe_allow_html=True,
        )

    if not check_health():
        error_box("Florence-2 is not ready")
        st.markdown(
            """
            <p style="color: #6B7280; font-size: 0.9rem;">
            Please install the Florence-2 dependencies: <code>transformers</code>, <code>torch</code>,
            <code>torchvision</code>, <code>einops</code>, and <code>timm</code>.
            </p>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Retry Connection", key="retry_engine"):
            st.rerun()
        return

    stats = get_folder_stats()

    if compact:
        c1, c2 = st.columns(2, gap="small")
        with c1:
            status_card("📥", stats["input"], "Images")
        with c2:
            status_card("🕒", stats["pending"], "Queue")
        c3, c4 = st.columns(2, gap="small")
        with c3:
            status_card("✅", stats["reviewed"], "Approved")
        with c4:
            status_card("⚠", stats["errors"], "Errors")
    else:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            status_card("Input", stats["input"], "Input Images")
        with c2:
            status_card("Pending", stats["pending"], "Pending Review")
        with c3:
            status_card("Done", stats["reviewed"], "Approved")
        with c4:
            status_card("Warn", stats["errors"], "Errors")

    if compact:
        if st.button("⚡ Process", width="stretch", key="process_all", type="primary"):
            _run_batch_processing()
        with st.container():
            if st.button("📂 Folder", width="stretch", key="open_input"):
                _open_folder(str(INPUT_DIR))
    else:
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Open Input Folder", width="stretch", key="open_input"):
                _open_folder(str(INPUT_DIR))

        with col2:
            if st.button(
                "Process All Images",
                width="stretch",
                key="process_all",
                type="primary",
            ):
                _run_batch_processing()

    if stats["total_processed"] > 0:
        st.markdown("#### Recent Activity")

        recent_files = sorted(
            PROCESSED_JSON_DIR.glob("*.json"),
            key=lambda f: f.stat().st_mtime,
            reverse=True,
        )[:3 if compact else 5]

        for json_file in recent_files:
            try:
                data = json.loads(json_file.read_text(encoding="utf-8"))
                image_name = data.get("image", json_file.stem)
                status = data.get("status", "unknown")
                status_icon = {"pending": "Pending", "reviewed": "Done", "error": "Error"}.get(
                    status,
                    "Info",
                )
                dot_color = {
                    "pending": "#d97706",
                    "reviewed": "#059669",
                    "error": "#dc2626",
                }.get(status, "#2563eb")
                st.markdown(
                    f"<div class='activity-item'>"
                    f"<span class='activity-dot' style='background:{dot_color};'></span>"
                    f"<span>{image_name}</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
            except Exception:
                continue
def _run_batch_processing():
    """Run batch processing with progress feedback."""
    progress_bar = st.progress(0, text="Starting processing...")
    status_text = st.empty()

    def on_progress(current, total, name):
        progress = current / total if total else 0
        progress_bar.progress(progress, text=f"Processing {current} of {total} images")
        status_text.markdown(f"Current: **{name}**")

    try:
        results = process_all_images(progress_callback=on_progress)
        progress_bar.empty()
        status_text.empty()

        if results:
            success_box(f"Successfully processed {len(results)} images.")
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
        os.startfile(path)
    except AttributeError:
        subprocess.Popen(["xdg-open", path])
    except Exception as e:
        st.error(f"Could not open folder: {e}")
