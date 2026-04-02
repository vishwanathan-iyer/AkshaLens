"""
Aksha Engine — OCR / Perception Layer
--------------------------------------
Sends fabric label images to the Ollama multimodal model and returns raw OCR text.
"""

from app.config import OCR_PROMPT, OCR_BACKEND, logger
from services.ollama_client import chat_with_image as ollama_chat
from services.florence_client import chat_with_image as florence_chat
from services.tesseract_client import chat_with_image as tesseract_chat


def extract_text(image_path: str, custom_prompt: str = None) -> str:
    """
    Extract text from a fabric label image using multimodal OCR.

    Args:
        image_path: Path to the image file.
        custom_prompt: Optional custom prompt (for supplier templates).

    Returns:
        Raw text response from the OCR model.
    """
    prompt = custom_prompt or OCR_PROMPT

    backend = OCR_BACKEND.lower()
    backend_model_override = None

    try:
        import streamlit as st
        backend = st.session_state.get("ocr_backend_override", OCR_BACKEND).lower()
        override_keys = {
            "ollama": "ollama_model_override",
            "florence2": "florence_model_override",
            "tesseract": "tesseract_lang_override",
        }
        backend_model_override = st.session_state.get(override_keys.get(backend, ""))
    except Exception:
        pass

    try:
        logger.info("Starting OCR extraction (%s) for: %s", backend, image_path)
        
        if backend == "florence2":
            raw_text = florence_chat(image_path, prompt, model=backend_model_override)
        elif backend == "tesseract":
            raw_text = tesseract_chat(image_path, prompt, model=backend_model_override)
        else:
            raw_text = ollama_chat(image_path, prompt, model=backend_model_override)
            
        logger.info("OCR extraction complete for: %s", image_path)
        return raw_text

    except RuntimeError as e:
        logger.error("OCR extraction failed for %s: %s", image_path, e)
        raise
    except Exception as e:
        logger.error("Unexpected error during OCR for %s: %s", image_path, e)
        raise RuntimeError(f"Image not clear or could not be processed: {e}")
