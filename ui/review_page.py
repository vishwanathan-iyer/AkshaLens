"""
Review Page — Screen 2 (Pending Queue)
---------------------------------------
Left: Image preview. Right: Editable fields with confidence visualization.
Action buttons: Approve, Skip, Mark Error. Supports filtering and bulk approval.
"""

import json
import streamlit as st
from pathlib import Path

from app.config import INPUT_DIR, PROCESSED_JSON_DIR, FABRIC_TYPES, STANDARD_COLORS, logger
from app.lens_runner import get_pending_records
from core.viveka_validator import (
    validate,
    get_low_confidence_fields,
    approve_record,
    mark_error,
)
from ui.theme import inject_custom_css
from ui.components import (
    styled_field,
    composition_editor,
    shrinkage_editor,
    confidence_badge,
    confidence_emoji,
    warning_box,
    success_box,
    error_box,
)


def render():
    """Render the Review page."""
    inject_custom_css()

    st.markdown("## 🔍 Review Pending Labels")

    # ---- Load pending records ----
    records = get_pending_records()

    if not records:
        st.markdown("---")
        st.markdown(
            """
            <div style="text-align: center; padding: 3rem 1rem;">
                <p style="font-size: 3rem;">📭</p>
                <h3 style="color: #6B7280;">No Labels Pending Review</h3>
                <p style="color: #9CA3AF;">
                    Process some images first, or drop them in the input folder.<br/>
                    They'll appear here once processed.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # ---- Filter Controls ----
    st.markdown("---")
    filter_col1, filter_col2, filter_col3 = st.columns([2, 1, 1])

    with filter_col1:
        st.markdown(f"**{len(records)}** labels pending review")

    with filter_col2:
        show_low_conf = st.toggle(
            "🔴 Low confidence only",
            key="filter_low_conf",
            value=False,
        )

    with filter_col3:
        enable_bulk = st.toggle(
            "☑️ Bulk mode",
            key="enable_bulk",
            value=False,
        )

    # Filter records if needed
    if show_low_conf:
        records = [
            r for r in records
            if len(get_low_confidence_fields(r)) > 0
        ]
        if not records:
            warning_box("No low-confidence entries found. All fields look good!")
            return

    # ---- Bulk Approval ----
    if enable_bulk:
        _render_bulk_mode(records)
        return

    # ---- Single Record Navigation ----
    if "review_index" not in st.session_state:
        st.session_state.review_index = 0

    # Clamp index
    idx = st.session_state.review_index
    if idx >= len(records):
        st.session_state.review_index = 0
        idx = 0

    record = records[idx]

    # ---- Navigation Bar ----
    nav_c1, nav_c2, nav_c3 = st.columns([1, 3, 1])
    with nav_c1:
        if st.button("⬅️ Previous", disabled=idx == 0, key="prev_record"):
            st.session_state.review_index = max(0, idx - 1)
            st.rerun()
    with nav_c2:
        st.markdown(
            f"<p style='text-align: center; color: #6B7280;'>"
            f"Reviewing <b>{idx + 1}</b> of <b>{len(records)}</b></p>",
            unsafe_allow_html=True,
        )
    with nav_c3:
        if st.button("Next ➡️", disabled=idx >= len(records) - 1, key="next_record"):
            st.session_state.review_index = min(len(records) - 1, idx + 1)
            st.rerun()

    st.markdown("---")

    # ---- Main Review Layout ----
    left_col, right_col = st.columns([1, 1])

    json_filename = record.get("_json_filename", "")
    prefix = f"review_{idx}"

    # ---- Left: Image Preview ----
    with left_col:
        st.markdown("### 📸 Label Image")
        image_name = record.get("image", "")
        image_path = INPUT_DIR / image_name

        if image_path.exists():
            st.image(str(image_path), use_container_width=True)
        else:
            st.markdown(
                """
                <div style="background: #F3F4F6; border-radius: 12px; padding: 3rem;
                            text-align: center; border: 2px dashed #D1D5DB;">
                    <p style="font-size: 2rem;">🖼️</p>
                    <p style="color: #9CA3AF;">Image not found</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Show validation warnings
        _, warnings = validate(record)
        if warnings:
            st.markdown("#### ⚠️ Validation Warnings")
            for w in warnings:
                warning_box(w)

        # Show low confidence fields
        low_fields = get_low_confidence_fields(record)
        if low_fields:
            st.markdown("#### 🔴 Low Confidence Fields")
            for f in low_fields:
                conf = record.get(f, {}).get("confidence", 0)
                st.markdown(
                    f"- **{f.replace('_', ' ').title()}** {confidence_badge(conf)}",
                    unsafe_allow_html=True,
                )

    # ---- Right: Editable Fields ----
    with right_col:
        st.markdown("### ✏️ Extracted Data")

        # Item No
        item_no_data = record.get("item_no", {})
        new_item_no = styled_field(
            "Item Number",
            item_no_data.get("value", ""),
            item_no_data.get("confidence", 0.5),
            f"{prefix}_item_no",
        )

        # Color
        color_data = record.get("color", {})
        color_conf = color_data.get("confidence", 0.5)
        st.markdown(
            f'<div class="{_conf_class(color_conf)}">'
            f'<small>Color {confidence_badge(color_conf)}</small></div>',
            unsafe_allow_html=True,
        )

        color_options = STANDARD_COLORS.copy()
        current_color = record.get("color_standardized", "Other")
        if current_color not in color_options:
            color_options.insert(0, current_color)

        selected_color_idx = (
            color_options.index(current_color)
            if current_color in color_options
            else 0
        )

        new_color = st.selectbox(
            "Color",
            options=color_options,
            index=selected_color_idx,
            key=f"{prefix}_color",
            label_visibility="collapsed",
        )

        # Allow manual override
        custom_color = st.text_input(
            "Custom color (leave empty to use selection above)",
            value="",
            key=f"{prefix}_custom_color",
        )
        if custom_color.strip():
            new_color = custom_color.strip()

        # Width
        width_data = record.get("width", {})
        new_width = styled_field(
            "Width",
            width_data.get("value", ""),
            width_data.get("confidence", 0.5),
            f"{prefix}_width",
        )

        # Weight
        weight_data = record.get("weight", {})
        new_weight = styled_field(
            "Weight",
            weight_data.get("value", ""),
            weight_data.get("confidence", 0.5),
            f"{prefix}_weight",
        )

        # Fabric Type
        st.markdown('<small>Fabric Type</small>', unsafe_allow_html=True)
        current_type = record.get("fabric_type", "Other")
        type_idx = (
            FABRIC_TYPES.index(current_type)
            if current_type in FABRIC_TYPES
            else len(FABRIC_TYPES) - 1
        )
        new_fabric_type = st.selectbox(
            "Fabric Type",
            options=FABRIC_TYPES,
            index=type_idx,
            key=f"{prefix}_fabric_type",
            label_visibility="collapsed",
        )

        # Composition
        new_composition = composition_editor(
            record.get("composition", {}), prefix
        )

        # Shrinkage
        new_shrinkage = shrinkage_editor(
            record.get("shrinkage", {"weft": 0, "warp": 0}), prefix
        )

    # ---- Action Buttons ----
    st.markdown("---")
    btn_c1, btn_c2, btn_c3, btn_c4 = st.columns([1, 1, 1, 1])

    with btn_c1:
        approve_clicked = st.button(
            "✅ Approve",
            use_container_width=True,
            key=f"{prefix}_approve",
            type="primary",
        )

    with btn_c2:
        skip_clicked = st.button(
            "⏭️ Skip",
            use_container_width=True,
            key=f"{prefix}_skip",
        )

    with btn_c3:
        error_clicked = st.button(
            "❌ Mark Error",
            use_container_width=True,
            key=f"{prefix}_error",
        )

    with btn_c4:
        if st.button("🔄 Refresh", use_container_width=True, key=f"{prefix}_refresh"):
            st.rerun()

    # ---- Handle Actions ----
    if approve_clicked:
        _handle_approve(
            record, json_filename, new_item_no, new_color, new_width,
            new_weight, new_fabric_type, new_composition, new_shrinkage, low_fields
        )

    if skip_clicked:
        st.session_state.review_index = min(len(records) - 1, idx + 1)
        st.rerun()

    if error_clicked:
        if mark_error(json_filename, "Manually marked as error"):
            success_box("Record moved to error folder.")
            st.session_state.review_index = max(0, idx)
            st.rerun()
        else:
            error_box("Failed to mark record as error.")


def _handle_approve(
    record, json_filename, item_no, color, width,
    weight, fabric_type, composition, shrinkage, low_fields
):
    """Handle the approve button click."""
    # Build updated record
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

    # Warn if low-confidence fields were left unedited
    if low_fields:
        unchanged_low = []
        for f in low_fields:
            original_val = record.get(f, {}).get("value", "")
            new_val = updated.get(f, {}).get("value", "")
            if original_val == new_val:
                unchanged_low.append(f.replace("_", " ").title())

        if unchanged_low:
            warning_box(
                f"Low confidence fields left unedited: {', '.join(unchanged_low)}. "
                f"Please verify these values are correct."
            )
            # Still approve — user was warned
            import time
            time.sleep(1)

    if approve_record(json_filename, updated):
        success_box("✅ Record approved and saved!")
        st.rerun()
    else:
        error_box("Failed to approve record.")


def _render_bulk_mode(records):
    """Render bulk approval interface."""
    st.markdown("### ☑️ Bulk Review")
    st.markdown("Select records to approve in batch:")

    selected = []
    for i, rec in enumerate(records):
        img_name = rec.get("image", "Unknown")
        item_no = rec.get("item_no", {}).get("value", "N/A")
        low_fields = get_low_confidence_fields(rec)
        low_indicator = f" 🔴 {len(low_fields)} low-conf" if low_fields else ""

        is_selected = st.checkbox(
            f"📸 {img_name} — Item: {item_no}{low_indicator}",
            key=f"bulk_{i}",
        )
        if is_selected:
            selected.append(rec)

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**{len(selected)}** of **{len(records)}** selected")

    with col2:
        if st.button(
            f"✅ Approve {len(selected)} Records",
            disabled=len(selected) == 0,
            type="primary",
            use_container_width=True,
            key="bulk_approve",
        ):
            success_count = 0
            for rec in selected:
                fn = rec.get("_json_filename", "")
                if fn and approve_record(fn):
                    success_count += 1

            success_box(f"Approved {success_count} records!")
            st.rerun()


def _conf_class(score: float) -> str:
    """Get CSS class for confidence score."""
    if score >= 0.9:
        return "confidence-high"
    elif score >= 0.7:
        return "confidence-medium"
    return "confidence-low"
