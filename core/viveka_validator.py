"""
Viveka Validator — Discernment and Validation
----------------------------------------------
Validates parsed fabric data records and manages approval/error workflows.
"""

import json
import re
import shutil
from pathlib import Path
from typing import Tuple

from app.config import (
    PROCESSED_JSON_DIR,
    REVIEWED_DIR,
    ERROR_DIR,
    logger,
)


def validate(record: dict) -> Tuple[bool, list[str]]:
    """
    Validate a parsed fabric record.

    Args:
        record: The canonical data record.

    Returns:
        Tuple of (is_valid, list_of_warnings).
    """
    warnings = []

    # --- Composition validation ---
    composition = record.get("composition", {})
    if composition:
        total = sum(composition.values())
        if abs(total - 100) > 5:
            warnings.append(
                f"Composition total is {total}% (expected ~100%)"
            )
    else:
        warnings.append("No composition data found")

    # --- Width validation ---
    width_val = _extract_value(record.get("width"))
    if width_val:
        if not re.match(r"^\d+(\.\d+)?CM$", width_val, re.IGNORECASE):
            warnings.append(f"Width format unexpected: '{width_val}' (expected e.g. '165CM')")
    else:
        warnings.append("Width is missing")

    # --- Weight validation ---
    weight_val = _extract_value(record.get("weight"))
    if weight_val:
        if not re.match(r"^\d+(\.\d+)?OZ$", weight_val, re.IGNORECASE):
            warnings.append(f"Weight format unexpected: '{weight_val}' (expected e.g. '12.2OZ')")
    else:
        warnings.append("Weight is missing")

    # --- Shrinkage validation ---
    shrinkage = record.get("shrinkage", {})
    if not shrinkage or (shrinkage.get("weft", 0) == 0 and shrinkage.get("warp", 0) == 0):
        warnings.append("Shrinkage data missing or zero")

    # --- Required fields ---
    item_no = _extract_value(record.get("item_no"))
    if not item_no:
        warnings.append("Item number is missing")

    color = _extract_value(record.get("color"))
    if not color:
        warnings.append("Color is missing")

    is_valid = len(warnings) == 0
    return is_valid, warnings


def get_low_confidence_fields(record: dict, threshold: float = 0.7) -> list[str]:
    """Return field names with confidence below threshold."""
    low_fields = []
    for field_name in ["item_no", "color", "width", "weight"]:
        field = record.get(field_name, {})
        if isinstance(field, dict):
            conf = field.get("confidence", 1.0)
            try:
                if float(conf) < threshold:
                    low_fields.append(field_name)
            except (ValueError, TypeError):
                low_fields.append(field_name)
    return low_fields


def approve_record(json_filename: str, updated_data: dict = None) -> bool:
    """
    Approve a record: update status and move JSON to reviewed folder.

    Args:
        json_filename: Name of the JSON file (not full path).
        updated_data: Optional updated record data to save before moving.

    Returns:
        True if successful.
    """
    src_path = PROCESSED_JSON_DIR / json_filename

    if not src_path.exists():
        logger.error("Cannot approve: file not found: %s", src_path)
        return False

    try:
        if updated_data:
            updated_data["status"] = "reviewed"
            src_path.write_text(json.dumps(updated_data, indent=2), encoding="utf-8")
        else:
            # Read, update status, write back
            data = json.loads(src_path.read_text(encoding="utf-8"))
            data["status"] = "reviewed"
            src_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        # Move to reviewed folder
        dst_path = REVIEWED_DIR / json_filename
        shutil.move(str(src_path), str(dst_path))
        logger.info("Record approved and moved: %s → reviewed/", json_filename)
        return True

    except Exception as e:
        logger.error("Failed to approve record %s: %s", json_filename, e)
        return False


def mark_error(json_filename: str, error_reason: str = "") -> bool:
    """
    Mark a record as error and move JSON to error folder.

    Args:
        json_filename: Name of the JSON file.
        error_reason: Optional reason for the error.

    Returns:
        True if successful.
    """
    src_path = PROCESSED_JSON_DIR / json_filename

    if not src_path.exists():
        logger.error("Cannot mark error: file not found: %s", src_path)
        return False

    try:
        data = json.loads(src_path.read_text(encoding="utf-8"))
        data["status"] = "error"
        if error_reason:
            data["error_reason"] = error_reason
        src_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        # Move to error folder
        dst_path = ERROR_DIR / json_filename
        shutil.move(str(src_path), str(dst_path))
        logger.info("Record marked as error: %s → error/", json_filename)
        return True

    except Exception as e:
        logger.error("Failed to mark error for %s: %s", json_filename, e)
        return False


def _extract_value(field) -> str:
    """Extract value from a field dict or return as string."""
    if isinstance(field, dict):
        return str(field.get("value", ""))
    return str(field) if field else ""
