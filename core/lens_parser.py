"""
Lens Parser — Data Formatting and Focusing
--------------------------------------------
Parses the raw OCR JSON response into the canonical AkshaLens data model,
applying normalizations for width, weight, composition, and shrinkage.
"""

import json
import re
from typing import Any

from app.config import logger


def parse_ocr_response(raw_text: str, image_name: str) -> dict:
    """
    Parse the raw OCR model output into the canonical data model.

    Args:
        raw_text: Raw text response from the OCR model (expected JSON).
        image_name: Original image filename.

    Returns:
        Canonical record dictionary with confidence scores.
    """
    # Try to extract JSON from the response (model may wrap it in markdown)
    json_str = _extract_json_block(raw_text)
    
    try:
        parsed = json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.warning("Failed to parse OCR JSON for %s: %s", image_name, e)
        # Return a skeleton record with empty values
        return _empty_record(image_name, raw_text)

    # Build canonical record
    record = {
        "image": image_name,
        "item_no": _normalize_field(parsed.get("item_no"), "item_no"),
        "color": _normalize_field(parsed.get("color"), "color"),
        "width": _normalize_width(parsed.get("width")),
        "weight": _normalize_weight(parsed.get("weight")),
        "composition": _normalize_composition(parsed.get("composition", {})),
        "shrinkage": _normalize_shrinkage(parsed.get("shrinkage", {})),
        "fabric_type": parsed.get("fabric_type", "Other"),
        "color_standardized": _standardize_color(
            _get_value(parsed.get("color"))
        ),
        "ocr_raw": raw_text,
        "status": "pending",
    }

    logger.info("Parsed record for %s successfully", image_name)
    return record


def _extract_json_block(text: str) -> str:
    """Extract JSON from text, handling markdown code blocks."""
    # Try to find JSON in ```json ... ``` blocks
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if match:
        return match.group(1).strip()

    # Try to find raw JSON object
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return match.group(0).strip()

    return text.strip()


def _get_value(field: Any) -> str:
    """Extract value from a field that may be a dict with value/confidence or a plain string."""
    if isinstance(field, dict):
        return str(field.get("value", ""))
    return str(field) if field else ""


def _get_confidence(field: Any, default: float = 0.5) -> float:
    """Extract confidence from a field dict, or return default."""
    if isinstance(field, dict):
        conf = field.get("confidence", default)
        try:
            return max(0.0, min(1.0, float(conf)))
        except (ValueError, TypeError):
            return default
    return default


def _normalize_field(field: Any, name: str) -> dict:
    """Normalize a simple text field to {value, confidence}."""
    return {
        "value": _get_value(field),
        "confidence": _get_confidence(field),
    }


def _normalize_width(field: Any) -> dict:
    """Normalize width to standard format (e.g., '165CM')."""
    value = _get_value(field)
    confidence = _get_confidence(field)

    # Try to extract numeric value and ensure CM suffix
    match = re.search(r"(\d+(?:\.\d+)?)\s*(?:CM|cm|Cm)?", value)
    if match:
        numeric = match.group(1)
        # Remove trailing .0 if integer
        if "." in numeric and numeric.endswith("0"):
            try:
                numeric = str(int(float(numeric)))
            except ValueError:
                pass
        value = f"{numeric}CM"

    return {"value": value, "confidence": confidence}


def _normalize_weight(field: Any) -> dict:
    """Normalize weight to standard format (e.g., '12.2OZ')."""
    value = _get_value(field)
    confidence = _get_confidence(field)

    # Try to extract numeric value and ensure OZ suffix
    match = re.search(r"(\d+(?:\.\d+)?)\s*(?:OZ|oz|Oz)?", value)
    if match:
        numeric = match.group(1)
        value = f"{numeric}OZ"

    return {"value": value, "confidence": confidence}


def _normalize_composition(comp: Any) -> dict:
    """Normalize composition to numeric percentages."""
    if not isinstance(comp, dict):
        return {}

    normalized = {}
    for material, pct in comp.items():
        material_key = material.lower().strip()
        try:
            pct_val = int(float(pct))
            if 0 <= pct_val <= 100:
                normalized[material_key] = pct_val
        except (ValueError, TypeError):
            logger.warning("Invalid composition value for %s: %s", material, pct)

    return normalized


def _normalize_shrinkage(shrink: Any) -> dict:
    """Normalize shrinkage to numeric weft/warp values."""
    if not isinstance(shrink, dict):
        return {"weft": 0, "warp": 0}

    result = {"weft": 0, "warp": 0}
    for key in ["weft", "warp"]:
        val = shrink.get(key, 0)
        try:
            result[key] = round(float(val), 1)
        except (ValueError, TypeError):
            # Try to extract numeric from string
            match = re.search(r"(\d+(?:\.\d+)?)", str(val))
            if match:
                result[key] = round(float(match.group(1)), 1)

    return result


def _standardize_color(color_text: str) -> str:
    """Map a color value to a standardized name."""
    if not color_text:
        return "Other"

    from app.config import STANDARD_COLORS

    color_upper = color_text.strip().upper()

    # Direct match
    for std_color in STANDARD_COLORS:
        if std_color.upper() == color_upper:
            return std_color

    # Partial match
    for std_color in STANDARD_COLORS:
        if std_color.upper() in color_upper or color_upper in std_color.upper():
            return std_color

    return color_text.strip().title()


def _empty_record(image_name: str, raw_text: str) -> dict:
    """Return a skeleton record when parsing fails."""
    return {
        "image": image_name,
        "item_no": {"value": "", "confidence": 0.0},
        "color": {"value": "", "confidence": 0.0},
        "width": {"value": "", "confidence": 0.0},
        "weight": {"value": "", "confidence": 0.0},
        "composition": {},
        "shrinkage": {"weft": 0, "warp": 0},
        "fabric_type": "Other",
        "color_standardized": "Other",
        "ocr_raw": raw_text,
        "status": "pending",
    }
