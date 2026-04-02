"""
Aksha Engine
------------
Runs OCR through the Florence-2 backend.
"""

from app.config import logger
from services.florence_client import chat_with_image as florence_chat


def extract_text(image_path: str) -> str:
    """
    Extract OCR text from an image with Florence-2.

    Args:
        image_path: Path to the image file.

    Returns:
        Raw OCR text returned by Florence-2.
    """
    model_override = None

    try:
        import streamlit as st

        model_override = st.session_state.get("florence_model_override")
    except Exception:
        pass

    try:
        logger.info("Starting OCR extraction (florence2) for: %s", image_path)
        raw_text = florence_chat(image_path, model=model_override)
        logger.info("OCR extraction complete for: %s", image_path)
        return raw_text
    except RuntimeError as e:
        logger.error("OCR extraction failed for %s: %s", image_path, e)
        raise
    except Exception as e:
        logger.error("Unexpected error during OCR for %s: %s", image_path, e)
        raise RuntimeError(f"Image not clear or could not be processed: {e}")
