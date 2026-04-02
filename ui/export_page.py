"""
Export Page
-----------
Generate and download the compiled Excel file from reviewed records.
"""

import os
import subprocess

import streamlit as st
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from app.config import OUTPUT_DIR, REVIEWED_DIR, logger
from app.lens_runner import get_reviewed_records
from ui.components import error_box, status_card, success_box
from ui.theme import inject_custom_css


def render(compact: bool = False):
    """Render the export page."""
    inject_custom_css()

    st.markdown("### Export" if compact else "## Export to Excel")

    records = get_reviewed_records()
    record_count = len(records)

    c1, c2, c3 = st.columns(3, gap="small")
    with c1:
        status_card("Done", record_count, "Approved Records")
    with c2:
        xlsx_path = OUTPUT_DIR / "master.xlsx"
        exists = "Yes" if xlsx_path.exists() else "No"
        status_card("File", exists, "Excel Generated")
    with c3:
        from app.config import ERROR_DIR

        error_count = sum(1 for _ in ERROR_DIR.glob("*.json")) if ERROR_DIR.exists() else 0
        status_card("Warn", error_count, "Error Records")

    if record_count == 0:
        st.info("No approved records yet. Approve labels in the review section first.")
        return

    st.markdown("#### Data Preview")

    preview_data = []
    for record in records:
        preview_data.append(
            {
                "Image": record.get("image", ""),
                "Item No": _get_val(record, "item_no"),
                "Color": record.get("color_standardized", _get_val(record, "color")),
                "Width": _get_val(record, "width"),
                "Weight": _get_val(record, "weight"),
                "Composition": _format_composition(record.get("composition", {})),
                "Shrinkage": _format_shrinkage(record.get("shrinkage", {})),
            }
        )

    st.dataframe(preview_data, width="stretch", hide_index=True, height=220 if compact else None)

    col1, col2 = st.columns([1, 1], gap="small")
    with col1:
        if st.button(
            "Generate Excel",
            width="stretch",
            key="generate_excel",
            type="primary",
        ):
            _generate_excel(records)

    with col2:
        xlsx_path = OUTPUT_DIR / "master.xlsx"
        if st.button(
            "Open Excel File",
            width="stretch",
            key="open_excel",
            disabled=not xlsx_path.exists(),
        ):
            _open_file(str(xlsx_path))

    if xlsx_path.exists():
        with open(xlsx_path, "rb") as file_handle:
            st.download_button(
                label="Download Excel",
                data=file_handle,
                file_name="master.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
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

        headers = [
            "Image Name",
            "Item No",
            "Color",
            "Width",
            "Weight",
            "Composition",
            "Shrinkage",
        ]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        for row_idx, record in enumerate(records, 2):
            row_data = [
                record.get("image", ""),
                _get_val(record, "item_no"),
                record.get("color_standardized", _get_val(record, "color")),
                _get_val(record, "width"),
                _get_val(record, "weight"),
                _format_composition(record.get("composition", {})),
                _format_shrinkage(record.get("shrinkage", {})),
            ]

            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.font = cell_font
                cell.alignment = cell_alignment
                cell.border = thin_border
                if row_idx % 2 == 0:
                    cell.fill = alt_fill

        col_widths = [20, 18, 12, 10, 10, 35, 20]
        for idx, width in enumerate(col_widths, 1):
            ws.column_dimensions[chr(64 + idx)].width = width

        ws.freeze_panes = "A2"
        wb.save(str(xlsx_path))
        logger.info("Excel file generated: %s (%d records)", xlsx_path, len(records))
        success_box(f"Excel file generated with {len(records)} records.")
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
    return ", ".join(f"{key.title()} {value}%" for key, value in comp.items() if value > 0)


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
        os.startfile(path)
    except AttributeError:
        subprocess.Popen(["xdg-open", path])
    except Exception as e:
        st.error(f"Could not open file: {e}")
