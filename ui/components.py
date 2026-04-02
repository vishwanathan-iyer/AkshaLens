"""
AkshaLens UI Components — Reusable Widgets
--------------------------------------------
Shared UI building blocks for the Streamlit interface.
"""

import streamlit as st


# ---------------------------------------------------------------------------
# Logo
# ---------------------------------------------------------------------------
PRIMARY_LOGO_SVG = """
<div class="logo-container">
<svg width="200" height="110" viewBox="0 0 220 120" xmlns="http://www.w3.org/2000/svg">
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
<svg width="200" height="110" viewBox="0 0 220 120" xmlns="http://www.w3.org/2000/svg">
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
    """Render the AkshaLens logo in the sidebar (white variant)."""
    st.sidebar.markdown(PRIMARY_LOGO_SVG, unsafe_allow_html=True)


def render_main_logo():
    """Render the AkshaLens logo in the main area (dark variant)."""
    st.markdown(LOGO_DARK_SVG, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Confidence Visualization
# ---------------------------------------------------------------------------
def confidence_class(score: float) -> str:
    """Return CSS class name for a confidence score."""
    if score >= 0.9:
        return "confidence-high"
    elif score >= 0.7:
        return "confidence-medium"
    else:
        return "confidence-low"


def confidence_badge(score: float) -> str:
    """Return HTML badge for a confidence score."""
    pct = int(score * 100)
    if score >= 0.9:
        return f'<span class="badge-high">🟢 {pct}%</span>'
    elif score >= 0.7:
        return f'<span class="badge-medium">🟡 {pct}%</span>'
    else:
        return f'<span class="badge-low">🔴 {pct}%</span>'


def confidence_emoji(score: float) -> str:
    """Return emoji indicator for confidence."""
    if score >= 0.9:
        return "🟢"
    elif score >= 0.7:
        return "🟡"
    else:
        return "🔴"


# ---------------------------------------------------------------------------
# Styled Input with Confidence
# ---------------------------------------------------------------------------
def styled_field(label: str, value: str, confidence: float, key: str) -> str:
    """
    Render a text input with a confidence-colored wrapper.
    Returns the edited value.
    """
    css_class = confidence_class(confidence)
    badge_html = confidence_badge(confidence)

    st.markdown(
        f'<div class="{css_class}">'
        f'<small>{label} {badge_html}</small>'
        f'</div>',
        unsafe_allow_html=True,
    )

    return st.text_input(
        label,
        value=value,
        key=key,
        label_visibility="collapsed",
    )


# ---------------------------------------------------------------------------
# Status Card
# ---------------------------------------------------------------------------
def status_card(icon: str, value: int | str, label: str):
    """Render a status metric card."""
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


# ---------------------------------------------------------------------------
# Composition Editor
# ---------------------------------------------------------------------------
def composition_editor(comp_dict: dict, prefix: str) -> dict:
    """
    Render expandable composition percentage inputs.

    Args:
        comp_dict: Current composition values.
        prefix: Key prefix for uniqueness.

    Returns:
        Updated composition dict.
    """
    from app.config import COMPOSITION_MATERIALS

    updated = {}

    with st.expander("📊 Composition Breakdown", expanded=True):
        cols = st.columns(3)
        for idx, material in enumerate(COMPOSITION_MATERIALS):
            current_val = comp_dict.get(material, 0)
            if current_val > 0 or material in comp_dict:
                col = cols[idx % 3]
                with col:
                    val = st.number_input(
                        material.title(),
                        min_value=0,
                        max_value=100,
                        value=int(current_val),
                        key=f"{prefix}_comp_{material}",
                        step=1,
                    )
                    if val > 0:
                        updated[material] = val

        # Allow adding new materials
        total = sum(updated.values())
        remaining = 100 - total

        if total > 0:
            if abs(total - 100) <= 5:
                st.markdown(
                    f'<div class="success-box">✅ Total: {total}%</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="warning-box">⚠️ Total: {total}% (expected ~100%)</div>',
                    unsafe_allow_html=True,
                )

    return updated


# ---------------------------------------------------------------------------
# Shrinkage Editor
# ---------------------------------------------------------------------------
def shrinkage_editor(shrink_dict: dict, prefix: str) -> dict:
    """Render weft/warp shrinkage inputs."""
    with st.expander("📐 Shrinkage Values", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            weft = st.number_input(
                "Weft (%)",
                min_value=0.0,
                max_value=50.0,
                value=float(shrink_dict.get("weft", 0)),
                key=f"{prefix}_shrink_weft",
                step=0.5,
            )
        with c2:
            warp = st.number_input(
                "Warp (%)",
                min_value=0.0,
                max_value=50.0,
                value=float(shrink_dict.get("warp", 0)),
                key=f"{prefix}_shrink_warp",
                step=0.5,
            )

    return {"weft": weft, "warp": warp}


# ---------------------------------------------------------------------------
# Warning / Info Boxes
# ---------------------------------------------------------------------------
def warning_box(message: str):
    """Render a styled warning box."""
    st.markdown(
        f'<div class="warning-box"><span class="warning-icon">⚠️</span>{message}</div>',
        unsafe_allow_html=True,
    )


def error_box(message: str):
    """Render a styled error box."""
    st.markdown(
        f'<div class="error-box">❌ {message}</div>',
        unsafe_allow_html=True,
    )


def success_box(message: str):
    """Render a styled success box."""
    st.markdown(
        f'<div class="success-box">✅ {message}</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Watcher Status Indicator
# ---------------------------------------------------------------------------
def watcher_status(is_active: bool):
    """Show the file watcher status indicator."""
    if is_active:
        st.markdown(
            '<span class="watcher-active">Auto-Processing Active</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="watcher-inactive">Auto-Processing Stopped</span>',
            unsafe_allow_html=True,
        )
