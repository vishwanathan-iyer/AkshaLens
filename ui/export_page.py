"""
Export Page — Screen 3
-----------------------
Generate and download the compiled Excel file from reviewed records.
"""

import os
import subprocess
import streamlit as st
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from app.config import OUTPUT_DIR, REVIEWED_DIR, logger
from app.lens_runner import get_reviewed_records
from ui.theme import inject_custom_css
from ui.components import (
    status_card,
    success_box,
    warning_box,
    error_box,
)


def render():
    """Render the Export page."""
    inject_custom_css()

    st.markdown("## 📊 Export to Excel")

    # ---- Stats ----
    records = get_reviewed_records()
    record_count = len(records)

    st.markdown("---")

    c1, c2, c3 = st.columns(3)
    with c1:
        status_card("✅", record_count, "Approved Records")
    with c2:
        xlsx_path = OUTPUT_DIR / "master.xlsx"
        exists = "Yes" if xlsx_path.exists() else "No"
        status_card("📄", exists, "Excel Generated")
    with c3:
        from app.config import ERROR_DIR
        error_count = sum(1 for _ in ERROR_DIR.glob("*.json")) if ERROR_DIR.exists() else 0
        status_card("⚠️", error_count, "Error Records")

    st.markdown("<br/>", unsafe_allow_html=True)

    if record_count == 0:
        st.markdown("---")
        st.markdown(
            """
            <div style="text-align: center; padding: 3rem 1rem;">
                <p style="font-size: 3rem;">📊</p>
                <h3 style="color: #6B7280;">No Approved Records Yet</h3>
                <p style="color: #9CA3AF;">
                    Approve some labels in the Review tab first.<br/>
                    They'll be available for export here.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # ---- Data Preview ----
    st.markdown("---")
    st.markdown("### 📋 Data Preview")

    preview_data = []
    for rec in records:
        preview_data.append({
            "Image": rec.get("image", ""),
            "Item No": _get_val(rec, "item_no"),
            "Color": rec.get("color_standardized", _get_val(rec, "color")),
            "Width": _get_val(rec, "width"),
            "Weight": _get_val(rec, "weight"),
            "Composition": _format_composition(rec.get("composition", {})),
            "Shrinkage": _format_shrinkage(rec.get("shrinkage", {})),
        })

    st.dataframe(
        preview_data,
        use_container_width=True,
        hide_index=True,
    )

    # ---- Action Buttons ----
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button(
            "📥 Generate Excel",
            use_container_width=True,
            key="generate_excel",
            type="primary",
        ):
            _generate_excel(records)

    with col2:
        xlsx_path = OUTPUT_DIR / "master.xlsx"
        if st.button(
            "📂 Open Excel File",
            use_container_width=True,
            key="open_excel",
            disabled=not xlsx_path.exists(),
        ):
            _open_file(str(xlsx_path))

    with col3:
        if st.button("🔄 Refresh", use_container_width=True, key="refresh_export"):
            st.rerun()

    # ---- Download Button ----
    xlsx_path = OUTPUT_DIR / "master.xlsx"
    if xlsx_path.exists():
        st.markdown("---")
        with open(xlsx_path, "rb") as f:
            st.download_button(
                label="⬇️ Download Excel",
                data=f,
                file_name="master.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="download_excel",
            )


def _generate_excel(records: list[dict]):
    """Generate the master Excel file from reviewed records."""
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        xlsx_path = OUTPUT_DIR / "master.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Fabric Data"

        # ---- Styles ----
        header_font = Font(name="Calibri", bold=True, size=12, color="FFFFFF")
        header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell_font = Font(name="Calibri", size=11)
        cell_alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        thin_border = Border(
            left=Side(style="thin", color="D1D5DB"),
            right=Side(style="thin", color="D1D5DB"),
            top=Side(style="thin", color="D1D5DB"),
            bottom=Side(style="thin", color="D1D5DB"),
        )
        alt_fill = PatternFill(start_color="F3F4F6", end_color="F3F4F6", fill_type="solid")

        # ---- Headers ----
        headers = [
            "Image Name", "Item No", "Color", "Width",
            "Weight", "Composition", "Shrinkage",
        ]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        # ---- Data Rows ----
        for row_idx, rec in enumerate(records, 2):
            row_data = [
                rec.get("image", ""),
                _get_val(rec, "item_no"),
                rec.get("color_standardized", _get_val(rec, "color")),
                _get_val(rec, "width"),
                _get_val(rec, "weight"),
                _format_composition(rec.get("composition", {})),
                _format_shrinkage(rec.get("shrinkage", {})),
            ]

            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.font = cell_font
                cell.alignment = cell_alignment
                cell.border = thin_border

                # Alternate row coloring
                if row_idx % 2 == 0:
                    cell.fill = alt_fill

        # ---- Column Widths ----
        col_widths = [20, 18, 12, 10, 10, 35, 20]
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width

        # ---- Freeze Header ----
        ws.freeze_panes = "A2"

        wb.save(str(xlsx_path))
        logger.info("Excel file generated: %s (%d records)", xlsx_path, len(records))
        success_box(f"Excel file generated with {len(records)} records!")

    except Exception as e:
        logger.error("Failed to generate Excel: %s", e)
        error_box(f"Failed to generate Excel: {e}")


def _get_val(record: dict, field: str) -> str:
    """Get value from a record field."""
    field_data = record.get(field, {})
    if isinstance(field_data, dict):
        return str(field_data.get("value", ""))
    return str(field_data) if field_data else ""


def _format_composition(comp: dict) -> str:
    """Format composition dict as readable string."""
    if not comp:
        return ""
    parts = [f"{k.title()} {v}%" for k, v in comp.items() if v > 0]
    return ", ".join(parts)


def _format_shrinkage(shrink: dict) -> str:
    """Format shrinkage dict as readable string."""
    if not shrink:
        return ""
    weft = shrink.get("weft", 0)
    warp = shrink.get("warp", 0)
    return f"Weft: {weft}%, Warp: {warp}%"


def _open_file(path: str):
    """Open a file with the default system application."""
    try:
        os.startfile(path)  # Windows
    except AttributeError:
        subprocess.Popen(["xdg-open", path])  # Linux
    except Exception as e:
        st.error(f"Could not open file: {e}")
