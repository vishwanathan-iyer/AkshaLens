"""
Florence-2 Client
-----------------
Local inference integration with Microsoft's Florence-2 model 
using Hugging Face transformers.
"""

from pathlib import Path
from typing import Optional, Any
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
        from transformers import AutoProcessor, AutoModelForCausalLM
        import torch

        logger.info("Loading Florence-2 model: %s. This might take a moment.", model_id)
        
        # Determine device
        device = "cuda" if torch.cuda.is_available() else "cpu"
        # For CPU, typically float32 is better supported. For GPU, float16 saves VRAM.
        torch_dtype = torch.float16 if device == "cuda" else torch.float32

        # Load with trust_remote_code=True as Florence-2 relies on custom code
        _model = AutoModelForCausalLM.from_pretrained(
            model_id, 
            trust_remote_code=True,
            torch_dtype=torch_dtype
        ).to(device)
        
        _processor = AutoProcessor.from_pretrained(
            model_id, 
            trust_remote_code=True
        )
        logger.info("Florence-2 loaded successfully on %s", device)
    except ImportError as e:
        logger.error("Missing dependencies for Florence-2: %s", e)
        raise RuntimeError(
            "To use Florence-2, please install transformers, torch, torchvision, einops, and timm."
        )
    except Exception as e:
        logger.error("Failed to load Florence-2 model: %s", e)
        raise RuntimeError(f"Error loading Florence-2: {e}")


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
    Send an image + prompt to Florence-2 locally.

    Args:
        image_path: Path to the image file.
        prompt: The instruction prompt for the model. 
                For Florence-2, we often use generic prompts like '<OCR>' or '<OCR_WITH_REGION>', 
                but we pass the custom prompt if provided. Let's prepend it with <OCR> task.
        model: Model name (defaults to config value).

    Returns:
        The model's text response.
    """
    model_id = model or FLORENCE_MODEL
    
    _load_model_and_processor(model_id)

    try:
        from PIL import Image
        import torch

        # Prepare image
        image = Image.open(image_path)
        if image.mode != "RGB":
            image = image.convert("RGB")

        # Florence-2 often expects a specific task prompt. 
        # Since we have a complex JSON prompt, we'll feed it as is, 
        # but prepend with <OCR> to trick it into reading text if needed, 
        # or just pass the prompt directly as text. 
        # Florence-2 works best with specific prefixes like "<OCR>" or "<DocVQA>". 
        # We will wrap the user prompt in <DocVQA>.
        task_prompt = "<DocVQA>"
        full_prompt = f"{task_prompt}{prompt}"

        device = _model.device
        torch_dtype = _model.dtype

        inputs = _processor(text=full_prompt, images=image, return_tensors="pt").to(device, torch_dtype)

        logger.info("Running Florence-2 generation...")
        generated_ids = _model.generate(
            input_ids=inputs["input_ids"],
            pixel_values=inputs["pixel_values"],
            max_new_tokens=1024,
            num_beams=3,
        )

        generated_text = _processor.batch_decode(generated_ids, skip_special_tokens=False)[0]

        parsed_answer = _processor.post_process_generation(
            generated_text, 
            task=task_prompt, 
            image_size=(image.width, image.height)
        )

        # For DocVQA, it returns dict with the task_prompt as key
        result_text = parsed_answer.get(task_prompt, generated_text)
        
        logger.info("Florence-2 response received (%d chars)", len(str(result_text)))
        return str(result_text)

    except Exception as e:
        logger.error("Unexpected error calling Florence-2: %s", e)
        raise RuntimeError(f"Florence-2 Error: {e}")
