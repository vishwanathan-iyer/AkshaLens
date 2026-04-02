"""
Lens Runner — Execution Flow Controller
-----------------------------------------
Orchestrates the OCR → Parse → Validate pipeline for single and batch processing.
"""

import json
import shutil
from pathlib import Path

from app.config import (
    INPUT_DIR,
    PROCESSED_JSON_DIR,
    IMAGE_EXTENSIONS,
    logger,
)
from core.aksha_engine import extract_text
from core.lens_parser import parse_ocr_response
from core.viveka_validator import validate


def process_single_image(image_path: str) -> dict:
    """
    Process a single image through the full OCR pipeline.

    Args:
        image_path: Path to the image file.

    Returns:
        The parsed and validated record dict.

    Raises:
        RuntimeError: If processing fails.
    """
    image_path = Path(image_path)
    image_name = image_path.name

    logger.info("Processing image: %s", image_name)

    try:
        # Step 1: OCR Extraction
        raw_text = extract_text(str(image_path))

        # Step 2: Parse and normalize
        record = parse_ocr_response(raw_text, image_name)

        # Step 3: Validate
        is_valid, warnings = validate(record)
        record["validation_warnings"] = warnings

        # Step 4: Save JSON
        json_filename = image_path.stem + ".json"
        json_path = PROCESSED_JSON_DIR / json_filename
        json_path.write_text(json.dumps(record, indent=2), encoding="utf-8")

        logger.info(
            "Image processed: %s (valid=%s, warnings=%d)",
            image_name, is_valid, len(warnings),
        )

        return record

    except Exception as e:
        logger.error("Failed to process image %s: %s", image_name, e)
        # Save error record
        error_record = {
            "image": image_name,
            "status": "error",
            "error_message": _humanize_error(str(e)),
            "ocr_raw": "",
        }
        json_filename = image_path.stem + ".json"
        json_path = PROCESSED_JSON_DIR / json_filename
        json_path.write_text(json.dumps(error_record, indent=2), encoding="utf-8")
        raise RuntimeError(_humanize_error(str(e)))


def process_all_images(progress_callback=None) -> list[dict]:
    """
    Process all unprocessed images in the input folder.

    Args:
        progress_callback: Optional callback(current, total, image_name).

    Returns:
        List of processed records.
    """
    # Find all image files in input dir
    image_files = [
        f for f in INPUT_DIR.iterdir()
        if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
    ]

    if not image_files:
        logger.info("No images found in input folder.")
        return []

    total = len(image_files)
    results = []

    for idx, img_path in enumerate(image_files):
        # Check if already processed
        json_filename = img_path.stem + ".json"
        if (PROCESSED_JSON_DIR / json_filename).exists():
            logger.info("Skipping already processed: %s", img_path.name)
            if progress_callback:
                progress_callback(idx + 1, total, img_path.name)
            continue

        try:
            record = process_single_image(str(img_path))
            results.append(record)
        except RuntimeError:
            pass  # Error already logged and saved

        if progress_callback:
            progress_callback(idx + 1, total, img_path.name)

    logger.info("Batch processing complete: %d/%d successful", len(results), total)
    return results


def get_pending_records() -> list[dict]:
    """Load all pending (unreviewed) records from the processed JSON folder."""
    records = []
    for json_file in sorted(PROCESSED_JSON_DIR.glob("*.json")):
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            if data.get("status") == "pending":
                data["_json_filename"] = json_file.name
                records.append(data)
        except (json.JSONDecodeError, Exception) as e:
            logger.warning("Failed to load record %s: %s", json_file.name, e)
    return records


def get_reviewed_records() -> list[dict]:
    """Load all reviewed records."""
    from app.config import REVIEWED_DIR

    records = []
    for json_file in sorted(REVIEWED_DIR.glob("*.json")):
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            data["_json_filename"] = json_file.name
            records.append(data)
        except (json.JSONDecodeError, Exception) as e:
            logger.warning("Failed to load reviewed record %s: %s", json_file.name, e)
    return records


def get_folder_stats() -> dict:
    """Get counts for each folder status."""
    input_count = sum(
        1 for f in INPUT_DIR.iterdir()
        if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
    ) if INPUT_DIR.exists() else 0

    pending_count = sum(
        1 for f in PROCESSED_JSON_DIR.glob("*.json")
        if _is_status(f, "pending")
    ) if PROCESSED_JSON_DIR.exists() else 0

    from app.config import REVIEWED_DIR, ERROR_DIR

    reviewed_count = sum(
        1 for _ in REVIEWED_DIR.glob("*.json")
    ) if REVIEWED_DIR.exists() else 0

    error_count = sum(
        1 for _ in ERROR_DIR.glob("*.json")
    ) if ERROR_DIR.exists() else 0

    return {
        "input": input_count,
        "pending": pending_count,
        "reviewed": reviewed_count,
        "errors": error_count,
        "total_processed": pending_count + reviewed_count + error_count,
    }


def _is_status(json_path: Path, status: str) -> bool:
    """Check if a JSON file has a specific status."""
    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
        return data.get("status") == status
    except Exception:
        return False


def _humanize_error(error_msg: str) -> str:
    """Convert technical errors into user-friendly messages."""
    error_msg_lower = error_msg.lower()

    if "connection" in error_msg_lower or "connect" in error_msg_lower:
        return "OCR Engine is not running. Please start it and try again."
    if "timeout" in error_msg_lower:
        return "The image took too long to process. Try a clearer photo."
    if "json" in error_msg_lower or "parse" in error_msg_lower:
        return "Some details could not be read from this label. Please review manually."
    if "image" in error_msg_lower and "clear" in error_msg_lower:
        return "Image not clear. Please retake the photo."

    return "Some details are missing. Please review the extracted data."
