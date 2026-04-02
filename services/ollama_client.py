"""
Ollama Client
-------------
HTTP integration with the local Ollama server for multimodal OCR.
"""

import base64
import json
import requests
from pathlib import Path

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL, logger


def check_health() -> bool:
    """Check if Ollama server is running and reachable."""
    try:
        resp = requests.get(OLLAMA_BASE_URL, timeout=5)
        return resp.status_code == 200
    except requests.ConnectionError:
        logger.warning("Ollama server not reachable at %s", OLLAMA_BASE_URL)
        return False
    except Exception as e:
        logger.error("Ollama health check failed: %s", e)
        return False


def list_models() -> list[str]:
    """List available models from Ollama."""
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return [m["name"] for m in data.get("models", [])]
    except Exception as e:
        logger.error("Failed to list Ollama models: %s", e)
    return []

def _compress_image(image_bytes: bytes, max_size: int = 800) -> bytes:
    """
    Compress and resize an image to reduce VRAM usage for local LLMs.
    
    Args:
        image_bytes: Original image bytes.
        max_size: Maximum longest dimension in pixels. Default 800 is a good 
                  balance for 2GB VRAM while retaining text legibility.
                  
    Returns:
        Compressed image bytes (JPEG format).
    """
    try:
        from PIL import Image
        import io
        
        with Image.open(io.BytesIO(image_bytes)) as img:
            # Convert to RGB to strip alpha channel which is unsupported by some models
            if img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")
            
            # Resize while maintaining aspect ratio (default downsampling filter is fine)
            img.thumbnail((max_size, max_size))
            
            # Save compressed image
            output = io.BytesIO()
            img.save(output, format="PNG")
            
            compressed_bytes = output.getvalue()
            
            # Log reduction
            original_kb = len(image_bytes) / 1024
            new_kb = len(compressed_bytes) / 1024
            logger.info("Image compressed: %.1fKB -> %.1fKB (max_size=%d)", 
                        original_kb, new_kb, max_size)
            
            return compressed_bytes
    except Exception as e:
        logger.warning("Image compression failed, using original: %s", e)
        return image_bytes


def chat_with_image(image_path: str, prompt: str, model: str = None) -> str:
    """
    Send an image + prompt to Ollama's multimodal chat endpoint.

    Args:
        image_path: Path to the image file.
        prompt: The instruction prompt for the model.
        model: Ollama model name (defaults to config value).

    Returns:
        The model's text response.

    Raises:
        RuntimeError: If the API call fails after retries.
    """
    model = model or OLLAMA_MODEL
    url = f"{OLLAMA_BASE_URL}/api/chat"

    # Mock response for testing the UI logic with text-only models
    if "mock" in model.lower():
        import time
        time.sleep(2)  # Simulate network delay
        logger.info("Using mock OCR response for testing non-vision model.")
        return """```json
{
  "item_no": {"value": "CL8215-2#", "confidence": 0.95},
  "color": {"value": "BLACK", "confidence": 0.98},
  "width": {"value": "165CM", "confidence": 0.92},
  "weight": {"value": "12.2OZ", "confidence": 0.88},
  "composition": {"cotton": 59, "polyester": 39, "viscose": 1, "spandex": 1},
  "shrinkage": {"weft": 14, "warp": 7},
  "fabric_type": "Denim"
}
```"""

    # Read, compress, and encode image to base64
    image_bytes = Path(image_path).read_bytes()
    compressed_bytes = _compress_image(image_bytes, max_size=384)
    encoded_image = base64.b64encode(compressed_bytes).decode("utf-8")

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
                "images": [encoded_image],
            }
        ],
        "stream": False,
        "options": {
            "temperature": 0.1,  # Low temperature for factual extraction
        },
    }

    max_retries = 2
    last_error = None

    for attempt in range(max_retries):
        try:
            logger.info(
                "Sending image to Ollama (model=%s, attempt=%d)", model, attempt + 1
            )
            resp = requests.post(url, json=payload, timeout=120)

            if resp.status_code == 200:
                result = resp.json()
                content = result.get("message", {}).get("content", "")
                logger.info("Ollama response received (%d chars)", len(content))
                return content
            else:
                last_error = f"HTTP {resp.status_code}: {resp.text[:200]}"
                logger.warning("Ollama returned error: %s", last_error)

        except requests.Timeout:
            last_error = "Request timed out (120s)"
            logger.warning("Ollama request timed out on attempt %d", attempt + 1)
        except requests.ConnectionError:
            last_error = "Cannot connect to OCR Engine"
            logger.error("Connection to Ollama failed")
            break  # Don't retry connection errors
        except Exception as e:
            last_error = str(e)
            logger.error("Unexpected error calling Ollama: %s", e)

    raise RuntimeError(f"OCR Engine error: {last_error}")
