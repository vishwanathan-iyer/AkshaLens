"""
Lens Parser — Data Formatting and Focusing
--------------------------------------------
Parses the raw OCR JSON response into the canonical AkshaLens data model,
applying normalizations for width, weight, composition, and shrinkage.
"""

import json
import re
from typing import Any

from app.config import COMPOSITION_MATERIALS, FABRIC_TYPES, STANDARD_COLORS, logger


def parse_ocr_response(raw_text: str, image_name: str) -> dict:
    """
    Parse the raw OCR model output into the canonical data model.

    Args:
        raw_text: Raw text response from the OCR model (expected JSON).
        image_name: Original image filename.

    Returns:
        Canonical record dictionary with confidence scores.
    """
    cleaned_text = _clean_ocr_text(raw_text)
    if _looks_like_prompt_echo(cleaned_text):
        logger.warning("OCR output for %s looks like prompt echo; returning empty record", image_name)
        return _empty_record(image_name, raw_text)

    # Only attempt JSON parsing when the response actually looks structured.
    json_str = _extract_json_block(raw_text)
    if json_str is None:
        return _parse_from_ocr_text(raw_text, image_name)

    try:
        parsed = json.loads(json_str)
        if not isinstance(parsed, dict):
            raise json.JSONDecodeError("Top-level JSON is not an object", json_str, 0)
    except json.JSONDecodeError as e:
        logger.warning("Failed to parse OCR JSON for %s: %s", image_name, e)
        return _parse_from_ocr_text(raw_text, image_name)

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


def _extract_json_block(text: str) -> str | None:
    """Extract JSON from text, handling markdown code blocks."""
    # Try to find JSON in ```json ... ``` blocks
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if match:
        return match.group(1).strip()

    stripped = text.strip()
    if stripped.startswith("{") and stripped.endswith("}"):
        return stripped

    # Try to find an embedded JSON object only when it looks like real JSON keys are present.
    match = re.search(r'(\{\s*"[^"]+"\s*:.*\})', text, re.DOTALL)
    if match:
        return match.group(1).strip()

    return None


def _parse_from_ocr_text(raw_text: str, image_name: str) -> dict:
    """Fallback parser for OCR/plain-text model outputs."""
    cleaned_text = _clean_ocr_text(raw_text)

    item_no, item_conf = _extract_item_no(cleaned_text)
    color, color_conf = _extract_color(cleaned_text)
    width, width_conf = _extract_measurement(cleaned_text, "CM")
    weight, weight_conf = _extract_measurement(cleaned_text, "OZ")
    composition = _extract_composition(cleaned_text)
    shrinkage = _extract_shrinkage(cleaned_text)
    fabric_type = _extract_fabric_type(cleaned_text)

    record = {
        "image": image_name,
        "item_no": {"value": item_no, "confidence": item_conf},
        "color": {"value": color, "confidence": color_conf},
        "width": _normalize_width({"value": width, "confidence": width_conf}),
        "weight": _normalize_weight({"value": weight, "confidence": weight_conf}),
        "composition": _normalize_composition(composition),
        "shrinkage": _normalize_shrinkage(shrinkage),
        "fabric_type": fabric_type,
        "color_standardized": _standardize_color(color),
        "ocr_raw": raw_text,
        "status": "pending",
    }

    extracted_fields = sum(
        1 for value in (
            item_no,
            color,
            width,
            weight,
            fabric_type if fabric_type != "Other" else "",
        ) if value
    ) + int(bool(composition)) + int(any(shrinkage.values()))

    if extracted_fields == 0:
        return _empty_record(image_name, raw_text)

    logger.info("Parsed OCR text heuristically for %s (%d fields)", image_name, extracted_fields)
    return record


def _clean_ocr_text(text: str) -> str:
    """Normalize OCR text for rule-based parsing."""
    text = text.replace("\r", "\n")
    text = re.sub(r"<[^>\n]+>", " ", text)
    text = re.sub(
        r"(?<!\s)(ITEM\s*NO\.?|COLOR|WEIGHT|WIDTH|COMPOSITION|SHRINKAGE|WEFT|WARP)",
        r" \1",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def _looks_like_prompt_echo(text: str) -> bool:
    """Detect when the model echoed the instruction prompt instead of reading the image."""
    lowered = text.lower()
    markers = [
        "you are a fabric label ocr assistant",
        "return only valid json",
        "extract these fields",
        "confidence score between 0.0 and 1.0",
    ]
    return sum(1 for marker in markers if marker in lowered) >= 2


def _extract_item_no(text: str) -> tuple[str, float]:
    """Extract an item/style number from OCR text."""
    patterns = [
        r"(?:item|style|art(?:icle)?|model)\s*(?:no|number|#)?\s*[:\-]?\s*([A-Z0-9][A-Z0-9\-/#]{2,})",
        r"\b([A-Z]{1,4}\d[A-Z0-9\-/#]{2,})\b",
        r"^([A-Z]{1,4}\d[A-Z0-9\-/#]*)",
    ]
    for idx, pattern in enumerate(patterns):
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            value = _cleanup_item_candidate(match.group(1).strip().upper())
            if value:
                return value, 0.9 if idx == 0 else 0.65
    return "", 0.0


def _extract_color(text: str) -> tuple[str, float]:
    """Extract color from OCR text using the configured standard color list."""
    for color in STANDARD_COLORS:
        pattern = rf"(?<![A-Za-z]){re.escape(color)}(?![A-Za-z])"
        if re.search(pattern, text, re.IGNORECASE):
            return color, 0.8

    match = re.search(r"color\s*[:\-]?\s*([A-Z][A-Z ]{2,20})", text, re.IGNORECASE)
    if match:
        cleaned = _cleanup_color_candidate(match.group(1))
        if cleaned:
            return cleaned, 0.65

    return "", 0.0


def _extract_measurement(text: str, unit: str) -> tuple[str, float]:
    """Extract width or weight style measurements."""
    label = "width" if unit.upper() == "CM" else "weight"
    if unit.upper() == "CM":
        value_pattern = r"(\d+(?:\.\d+)?)\s*CM"
    else:
        value_pattern = r"(\d+(?:\.\d+)?)(?:\.)?[O0]Z"

    label_pattern = rf"{label}\s*[:\-]?\s*{value_pattern}"
    match = re.search(label_pattern, text, re.IGNORECASE)
    if match:
        return f"{match.group(1)}{unit}", 0.85

    match = re.search(value_pattern, text, re.IGNORECASE)
    if match:
        return f"{match.group(1)}{unit}", 0.7

    return "", 0.0


def _extract_composition(text: str) -> dict[str, int]:
    """Extract composition percentages from OCR text."""
    aliases = {
        "c": "cotton",
        "cotton": "cotton",
        "t": "polyester",
        "poly": "polyester",
        "polyester": "polyester",
        "v": "viscose",
        "viscose": "viscose",
        "rayon": "rayon",
        "sp": "spandex",
        "spandex": "spandex",
        "elastane": "elastane",
        "lycra": "lycra",
        "n": "nylon",
        "nylon": "nylon",
        "wool": "wool",
        "linen": "linen",
        "silk": "silk",
        "acrylic": "acrylic",
        "modal": "modal",
        "tencel": "tencel",
        "bamboo": "bamboo",
    }

    composition = {}
    material_pattern = "|".join(sorted({*COMPOSITION_MATERIALS, *aliases.keys()}, key=len, reverse=True))

    for match in re.finditer(rf"(\d{{1,3}}(?:\.\d+)?)\s*%?\s*({material_pattern})\b", text, re.IGNORECASE):
        pct, material = match.group(1), match.group(2)
        material_key = aliases.get(material.lower(), material.lower())
        try:
            pct_val = int(round(float(pct)))
        except ValueError:
            continue
        if 0 <= pct_val <= 100:
            composition[material_key] = pct_val

    for match in re.finditer(rf"\b({material_pattern})\b\s*[:\-]?\s*(\d{{1,3}}(?:\.\d+)?)\s*%(?![A-Za-z])", text, re.IGNORECASE):
        material, pct = match.group(1), match.group(2)
        material_key = aliases.get(material.lower(), material.lower())
        try:
            pct_val = int(round(float(pct)))
        except ValueError:
            continue
        if 0 <= pct_val <= 100:
            composition[material_key] = pct_val

    return composition


def _extract_shrinkage(text: str) -> dict[str, float]:
    """Extract weft/warp shrinkage values from OCR text."""
    result = {"weft": 0.0, "warp": 0.0}
    for key in ("weft", "warp"):
        match = re.search(rf"{key}\s*[:\-\.]?\s*(\d+(?:\.\d+)?)\s*%?", text, re.IGNORECASE)
        if match:
            result[key] = float(match.group(1))
    return result


def _extract_fabric_type(text: str) -> str:
    """Infer fabric type from OCR text."""
    for fabric_type in FABRIC_TYPES:
        if re.search(rf"\b{re.escape(fabric_type)}\b", text, re.IGNORECASE):
            return fabric_type
    return "Other"


def _cleanup_item_candidate(value: str) -> str:
    """Trim merged color/unit suffixes from compact item-number OCR."""
    for marker in ("COLOR", "WIDTH", "WEIGHT", "COMPOSITION", "SHRINKAGE"):
        idx = value.find(marker)
        if idx > 0:
            value = value[:idx]
            break

    for color in sorted(STANDARD_COLORS, key=len, reverse=True):
        idx = value.find(color.upper())
        if idx > 0:
            value = value[:idx]
            break

    value = re.sub(r"\d+(?:\.\d+)?CM.*$", "", value, flags=re.IGNORECASE)
    value = re.sub(r"\d+(?:\.\d+)?(?:\.)?[O0]Z.*$", "", value, flags=re.IGNORECASE)
    value = value.rstrip("-/ ")
    return value


def _cleanup_color_candidate(value: str) -> str:
    """Extract a standard color from a noisy OCR color candidate."""
    value_upper = value.upper()
    for marker in ("WIDTH", "WEIGHT", "COMPOSITION", "SHRINKAGE", "ITEM", "NO"):
        idx = value_upper.find(marker)
        if idx > 0:
            value_upper = value_upper[:idx]
            break

    for color in sorted(STANDARD_COLORS, key=len, reverse=True):
        if color.upper() in value_upper:
            return color

    return value.strip().title() if value.strip() else ""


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
