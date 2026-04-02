"""
Florence-2 Client
-----------------
Local inference integration with Microsoft's Florence-2 model
using Hugging Face transformers.
"""

import os

from app.config import FLORENCE_MODEL, logger

# Global singletons for lazy loading
_model = None
_processor = None


def _load_model_and_processor(model_id: str):
    """Lazily load the Florence-2 model and processor."""
    global _model, _processor
    if _model is not None and _processor is not None:
        return

    try:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

        from transformers import AutoConfig, AutoModelForCausalLM, AutoProcessor
        import torch

        logger.info("Loading Florence-2 model: %s. This might take a moment.", model_id)

        # Determine device
        device = "cuda" if torch.cuda.is_available() else "cpu"
        # For CPU, typically float32 is better supported. For GPU, float16 saves VRAM.
        torch_dtype = torch.float16 if device == "cuda" else torch.float32

        load_kwargs = {
            "trust_remote_code": True,
            "local_files_only": True,
        }

        config = AutoConfig.from_pretrained(model_id, **load_kwargs)
        for attr_name in ("text_config", "language_config"):
            nested_config = getattr(config, attr_name, None)
            if nested_config is not None and not hasattr(nested_config, "forced_bos_token_id"):
                setattr(nested_config, "forced_bos_token_id", None)
        if not hasattr(config, "forced_bos_token_id"):
            setattr(config, "forced_bos_token_id", None)

        # Load with trust_remote_code=True as Florence-2 relies on custom code
        _model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch_dtype,
            config=config,
            **load_kwargs,
        ).to(device)

        _processor = AutoProcessor.from_pretrained(
            model_id,
            **load_kwargs,
        )
        logger.info("Florence-2 loaded successfully on %s", device)
    except ImportError as e:
        logger.error("Missing dependencies for Florence-2: %s", e)
        raise RuntimeError(
            "To use Florence-2, please install transformers, torch, torchvision, einops, and timm."
        )
    except Exception as e:
        logger.error("Failed to load Florence-2 model: %s", e)
        raise RuntimeError(
            "Error loading Florence-2. Make sure the model is available in the local Hugging Face cache. "
            f"Original error: {e}"
        )


def check_health() -> bool:
    """Check if Florence-2 dependencies are installed and available."""
    try:
        import transformers
        import torch
        import einops
        import timm
        return True
    except ImportError as e:
        logger.warning("Florence-2 health check failed (missing dependencies): %s", e)
        return False
    except Exception as e:
        logger.error("Florence-2 health check failed: %s", e)
        return False


def chat_with_image(image_path: str, prompt: str, model: str = None) -> str:
    """
    Send an image to Florence-2 locally and return OCR text.

    Args:
        image_path: Path to the image file.
        prompt: Unused for Florence-2 OCR mode. Kept for interface compatibility.
        model: Model name (defaults to config value).

    Returns:
        OCR text extracted from the image.
    """
    del prompt
    model_id = model or FLORENCE_MODEL

    _load_model_and_processor(model_id)

    try:
        from PIL import Image

        # Prepare image
        image = Image.open(image_path)
        if image.mode != "RGB":
            image = image.convert("RGB")

        # Florence-2 is much more reliable when used for OCR directly.
        # Structured extraction is handled by the parser layer after OCR.
        task_prompt = "<OCR>"

        device = _model.device
        inputs = _processor(text=task_prompt, images=image, return_tensors="pt").to(device)

        logger.info("Running Florence-2 OCR task %s...", task_prompt)
        generated_ids = _model.generate(
            input_ids=inputs["input_ids"],
            pixel_values=inputs["pixel_values"],
            max_new_tokens=512,
            num_beams=3,
        )

        generated_text = _processor.batch_decode(generated_ids, skip_special_tokens=False)[0]

        parsed_answer = _processor.post_process_generation(
            generated_text,
            task=task_prompt,
            image_size=(image.width, image.height)
        )

        if isinstance(parsed_answer, dict):
            result_text = parsed_answer.get(task_prompt, generated_text)
        else:
            result_text = parsed_answer or generated_text

        logger.info("Florence-2 response received (%d chars)", len(str(result_text)))
        return str(result_text)

    except Exception as e:
        logger.error("Unexpected error calling Florence-2: %s", e)
        raise RuntimeError(f"Florence-2 Error: {e}")
