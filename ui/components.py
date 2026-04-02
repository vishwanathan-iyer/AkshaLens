"""
AkshaLens UI Components
-----------------------
Shared UI building blocks for the Streamlit interface.
"""

import streamlit as st


PRIMARY_LOGO_SVG = """
<div class="logo-container">
<svg width="170" height="92" viewBox="0 0 220 120" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="110" cy="55" rx="90" ry="40" fill="none" stroke="white" stroke-width="3"/>
  <circle cx="110" cy="55" r="18" fill="#F59E0B"/>
  <circle cx="110" cy="55" r="8" fill="#111827"/>
  <g stroke="rgba(255,255,255,0.4)" stroke-width="0.5">
    <line x1="90" y1="55" x2="130" y2="55"/>
    <line x1="110" y1="35" x2="110" y2="75"/>
  </g>
  <text x="110" y="108" font-size="18" text-anchor="middle" fill="white"
        font-family="Inter, Arial, sans-serif" font-weight="600">AkshaLens</text>
</svg>
</div>
"""

LOGO_DARK_SVG = """
<div class="logo-container">
<svg width="170" height="92" viewBox="0 0 220 120" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="110" cy="55" rx="90" ry="40" fill="none" stroke="#1E3A8A" stroke-width="3"/>
  <circle cx="110" cy="55" r="18" fill="#F59E0B"/>
  <circle cx="110" cy="55" r="8" fill="#111827"/>
  <g stroke="#9CA3AF" stroke-width="0.5">
    <line x1="90" y1="55" x2="130" y2="55"/>
    <line x1="110" y1="35" x2="110" y2="75"/>
  </g>
  <text x="110" y="108" font-size="18" text-anchor="middle" fill="#111827"
        font-family="Inter, Arial, sans-serif" font-weight="600">AkshaLens</text>
</svg>
</div>
"""


def render_sidebar_logo():
    """Render the AkshaLens logo in the sidebar."""
    st.sidebar.markdown(PRIMARY_LOGO_SVG, unsafe_allow_html=True)


def render_main_logo():
    """Render the AkshaLens logo in the main area."""
    st.markdown(LOGO_DARK_SVG, unsafe_allow_html=True)


def confidence_class(score: float) -> str:
    """Return CSS class name for a confidence score."""
    if score >= 0.9:
        return "confidence-high"
    if score >= 0.7:
        return "confidence-medium"
    return "confidence-low"


def confidence_badge(score: float) -> str:
    """Return HTML badge for a confidence score."""
    pct = int(score * 100)
    if score >= 0.9:
        return f'<span class="badge-high">{pct}%</span>'
    if score >= 0.7:
        return f'<span class="badge-medium">{pct}%</span>'
    return f'<span class="badge-low">{pct}%</span>'


def confidence_emoji(score: float) -> str:
    """Return a simple confidence marker."""
    if score >= 0.9:
        return "High"
    if score >= 0.7:
        return "Mid"
    return "Low"


def styled_field(label: str, value: str, confidence: float, key: str) -> str:
    """Render a standard text input with confidence state."""
    css_class = confidence_class(confidence)
    badge_html = confidence_badge(confidence)

    st.markdown(
        f'<div class="{css_class}"><small>{label} {badge_html}</small></div>',
        unsafe_allow_html=True,
    )

    return st.text_input(
        label,
        value=value,
        key=key,
        label_visibility="collapsed",
    )


def compact_text_field(label: str, value: str, confidence: float, key: str) -> str:
    """Render a compact single-row text field."""
    label_col, input_col, badge_col = st.columns([1.0, 2.7, 0.9], gap="small")
    with label_col:
        st.markdown(f'<div class="compact-field-label">{label}</div>', unsafe_allow_html=True)
    with input_col:
        updated = st.text_input(
            label,
            value=value,
            key=key,
            label_visibility="collapsed",
        )
    with badge_col:
        st.markdown(
            f'<div class="compact-field-badge">{confidence_badge(confidence)}</div>',
            unsafe_allow_html=True,
        )
    return updated


def compact_select_field(
    label: str,
    options: list[str],
    index: int,
    key: str,
    confidence: float | None = None,
) -> str:
    """Render a compact single-row select field."""
    label_col, input_col, badge_col = st.columns([1.0, 2.7, 0.9], gap="small")
    with label_col:
        st.markdown(f'<div class="compact-field-label">{label}</div>', unsafe_allow_html=True)
    with input_col:
        selected = st.selectbox(
            label,
            options=options,
            index=index,
            key=key,
            label_visibility="collapsed",
        )
    with badge_col:
        badge = '<span class="badge-high">Manual</span>' if confidence is None else confidence_badge(confidence)
        st.markdown(f'<div class="compact-field-badge">{badge}</div>', unsafe_allow_html=True)
    return selected


def status_card(icon: str, value: int | str, label: str):
    """Render a compact status metric card."""
    st.markdown(
        f"""
        <div class="status-card">
            <div class="card-icon">{icon}</div>
            <div class="card-value">{value}</div>
            <div class="card-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def composition_editor(comp_dict: dict, prefix: str) -> dict:
    """Render compact composition inputs with visible empty fields."""
    from app.config import COMPOSITION_MATERIALS

    updated = {}

    with st.expander("Composition", expanded=True):
        cols = st.columns(4, gap="small")
        for idx, material in enumerate(COMPOSITION_MATERIALS):
            with cols[idx % 4]:
                st.markdown(f'<div class="compact-field-label-top">{material.title()}</div>', unsafe_allow_html=True)
                raw_value = st.text_input(
                    material.title(),
                    value="" if material not in comp_dict else str(comp_dict.get(material, "")),
                    key=f"{prefix}_comp_{material}",
                    label_visibility="collapsed",
                )
                if raw_value.strip():
                    try:
                        value = int(float(raw_value.strip()))
                    except ValueError:
                        continue
                    if 0 <= value <= 100:
                        updated[material] = value

        total = sum(updated.values())
        if total > 0:
            if abs(total - 100) <= 5:
                st.markdown(f'<div class="success-box">Total: {total}%</div>', unsafe_allow_html=True)
            else:
                st.markdown(
                    f'<div class="warning-box"><span class="warning-icon">Warning</span>Total: {total}% (expected about 100%)</div>',
                    unsafe_allow_html=True,
                )

    return updated


def shrinkage_editor(shrink_dict: dict, prefix: str) -> dict:
    """Render compact shrinkage inputs with visible empty fields."""
    with st.expander("Shrinkage", expanded=True):
        c1, c2 = st.columns(2, gap="small")
        with c1:
            st.markdown('<div class="compact-field-label-top">Weft (%)</div>', unsafe_allow_html=True)
            weft_raw = st.text_input(
                "Weft (%)",
                value="" if not shrink_dict.get("weft") else str(shrink_dict.get("weft")),
                key=f"{prefix}_shrink_weft",
                label_visibility="collapsed",
            )
        with c2:
            st.markdown('<div class="compact-field-label-top">Warp (%)</div>', unsafe_allow_html=True)
            warp_raw = st.text_input(
                "Warp (%)",
                value="" if not shrink_dict.get("warp") else str(shrink_dict.get("warp")),
                key=f"{prefix}_shrink_warp",
                label_visibility="collapsed",
            )

    return {
        "weft": _parse_float_input(weft_raw),
        "warp": _parse_float_input(warp_raw),
    }


def _parse_float_input(value: str) -> float:
    """Parse a numeric text input, returning 0.0 for blanks/invalid values."""
    if not value.strip():
        return 0.0
    try:
        return float(value.strip())
    except ValueError:
        return 0.0


def warning_box(message: str):
    """Render a styled warning box."""
    st.markdown(
        f'<div class="warning-box"><span class="warning-icon">Warning</span>{message}</div>',
        unsafe_allow_html=True,
    )


def error_box(message: str):
    """Render a styled error box."""
    st.markdown(
        f'<div class="error-box">Error: {message}</div>',
        unsafe_allow_html=True,
    )


def success_box(message: str):
    """Render a styled success box."""
    st.markdown(
        f'<div class="success-box">{message}</div>',
        unsafe_allow_html=True,
    )
