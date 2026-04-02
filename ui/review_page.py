"""
Review Page
-----------
Compact review workspace for pending records.
"""

import streamlit as st

from app.config import FABRIC_TYPES, INPUT_DIR, STANDARD_COLORS
from app.lens_runner import get_pending_records
from core.viveka_validator import (
    approve_record,
    get_low_confidence_fields,
    mark_error,
    validate,
)
from ui.components import (
    compact_select_field,
    compact_text_field,
    composition_editor,
    error_box,
    shrinkage_editor,
    success_box,
    warning_box,
)
from ui.theme import inject_custom_css


def render(compact: bool = False):
    """Render the review page."""
    inject_custom_css()
    if not compact:
        st.markdown("## Review Queue")

    records = get_pending_records()
    if not records:
        st.markdown("---")
        st.info("No labels are pending review. Process some images first.")
        return

    if "review_index" not in st.session_state:
        st.session_state.review_index = 0

    idx = min(st.session_state.review_index, len(records) - 1)
    st.session_state.review_index = idx
    record = records[idx]
    prefix = f"review_{idx}"
    json_filename = record.get("_json_filename", "")

    main_left, main_right = st.columns([1.08, 1.12], gap="medium")

    image_name = record.get("image", "")
    image_path = INPUT_DIR / image_name
    low_fields = get_low_confidence_fields(record)
    _, warnings = validate(record)

    with main_left:
        with st.container(height=460 if compact else None):
            if image_path.exists():
                st.image(str(image_path), width="stretch")
            else:
                warning_box("Image file not found.")

            if warnings:
                st.markdown("#### Warnings")
                for warning in warnings[:4]:
                    warning_box(warning)

            if low_fields:
                st.markdown("#### Attention")
                st.markdown(", ".join(field.replace("_", " ").title() for field in low_fields))

    with main_right:
        with st.container(height=460 if compact else None):
            item_no_data = record.get("item_no", {})
            color_data = record.get("color", {})
            width_data = record.get("width", {})
            weight_data = record.get("weight", {})

            new_item_no = compact_text_field(
                "Item No",
                item_no_data.get("value", ""),
                item_no_data.get("confidence", 0.0),
                f"{prefix}_item_no",
            )

            color_options = STANDARD_COLORS.copy()
            current_color = record.get("color_standardized", "Other")
            if current_color not in color_options:
                color_options.insert(0, current_color)
            new_color = compact_select_field(
                "Color",
                color_options,
                color_options.index(current_color),
                f"{prefix}_color",
                color_data.get("confidence", 0.0),
            )

            new_width = compact_text_field(
                "Width",
                width_data.get("value", ""),
                width_data.get("confidence", 0.0),
                f"{prefix}_width",
            )

            new_weight = compact_text_field(
                "Weight",
                weight_data.get("value", ""),
                weight_data.get("confidence", 0.0),
                f"{prefix}_weight",
            )

            current_type = record.get("fabric_type", "Other")
            type_index = FABRIC_TYPES.index(current_type) if current_type in FABRIC_TYPES else len(FABRIC_TYPES) - 1
            new_fabric_type = compact_select_field(
                "Fabric",
                FABRIC_TYPES,
                type_index,
                f"{prefix}_fabric_type",
            )

            compact_c1, compact_c2 = st.columns([1.22, 0.9], gap="small")
            with compact_c1:
                new_composition = composition_editor(record.get("composition", {}), prefix)
            with compact_c2:
                new_shrinkage = shrinkage_editor(record.get("shrinkage", {"weft": 0, "warp": 0}), prefix)

    approve_clicked = False
    error_clicked = False
    control_c1, control_c2, control_c3, control_c4, control_c5, control_c6 = st.columns(
        [0.78, 0.78, 3.15, 0.78, 1.0, 1.0],
        gap="small",
    )
    with control_c1:
        if st.button("◀", disabled=idx == 0, width="stretch", key="prev_record"):
            st.session_state.review_index = max(0, idx - 1)
            st.rerun()
    with control_c2:
        if st.button("▶", disabled=idx >= len(records) - 1, width="stretch", key="next_record"):
            st.session_state.review_index = min(len(records) - 1, idx + 1)
            st.rerun()
    with control_c3:
        st.markdown(
            f"<div class='review-card' style='text-align:center; padding:0.5rem 0.75rem;'>"
            f"Reviewing <b>{idx + 1}</b> of <b>{len(records)}</b> - <b>{record.get('image', '')}</b>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with control_c4:
        if st.button("⏭", width="stretch", key=f"{prefix}_skip"):
            st.session_state.review_index = min(len(records) - 1, idx + 1)
            st.rerun()
    with control_c5:
        approve_clicked = st.button("✓ Approve", width="stretch", type="primary", key=f"{prefix}_approve")
    with control_c6:
        error_clicked = st.button("✕ Error", width="stretch", key=f"{prefix}_error")

    if approve_clicked:
        _handle_approve(
            record,
            json_filename,
            new_item_no,
            new_color,
            new_width,
            new_weight,
            new_fabric_type,
            new_composition,
            new_shrinkage,
            low_fields,
        )

    if error_clicked:
        if mark_error(json_filename, "Manually marked as error"):
            success_box("Record moved to the error folder.")
            st.rerun()
        else:
            error_box("Failed to mark the record as error.")


def _handle_approve(
    record,
    json_filename,
    item_no,
    color,
    width,
    weight,
    fabric_type,
    composition,
    shrinkage,
    low_fields,
):
    """Approve the edited record."""
    updated = record.copy()
    updated.pop("_json_filename", None)
    updated["item_no"]["value"] = item_no
    updated["color"] = record.get("color", {})
    updated["color"]["value"] = color
    updated["color_standardized"] = color
    updated["width"]["value"] = width
    updated["weight"]["value"] = weight
    updated["fabric_type"] = fabric_type
    updated["composition"] = composition
    updated["shrinkage"] = shrinkage

    if low_fields:
        unchanged_low = []
        for field in low_fields:
            original_val = record.get(field, {}).get("value", "")
            new_val = updated.get(field, {}).get("value", "")
            if original_val == new_val:
                unchanged_low.append(field.replace("_", " ").title())

        if unchanged_low:
            warning_box(f"Low confidence fields left unchanged: {', '.join(unchanged_low)}")

    if approve_record(json_filename, updated):
        success_box("Record approved and saved.")
        st.rerun()
    else:
        error_box("Failed to approve the record.")
