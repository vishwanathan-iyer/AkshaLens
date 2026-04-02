"""
AkshaLens Configuration
-----------------------
Centralized paths, constants, and startup utilities.
"""

import sys
import logging
from pathlib import Path

# ---------------------------------------------------------------------------
# Base Directory Resolution
# ---------------------------------------------------------------------------
# When frozen (PyInstaller .exe), use the directory where the exe lives.
# During development, use the project root.
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Folder Paths
# ---------------------------------------------------------------------------
INPUT_DIR = BASE_DIR / "input_images"
PROCESSED_DIR = BASE_DIR / "processed"
PROCESSED_JSON_DIR = PROCESSED_DIR / "json"
REVIEWED_DIR = PROCESSED_DIR / "reviewed"
ERROR_DIR = PROCESSED_DIR / "error"
OUTPUT_DIR = BASE_DIR / "output"
TEMPLATES_DIR = BASE_DIR / "templates"
LOGS_DIR = BASE_DIR / "logs"

# ---------------------------------------------------------------------------
# OCR Settings
# ---------------------------------------------------------------------------
FLORENCE_MODEL = "microsoft/Florence-2-base"

# ---------------------------------------------------------------------------
# Fabric Types & Standard Colors
# ---------------------------------------------------------------------------
FABRIC_TYPES = [
    "Knit", "Woven", "Denim", "Jersey", "Rib", "Interlock",
    "Fleece", "Terry", "Satin", "Twill", "Poplin", "Oxford",
    "Chambray", "Corduroy", "Velvet", "Chiffon", "Organza", "Other"
]

STANDARD_COLORS = [
    "Black", "White", "Navy", "Red", "Blue", "Green", "Gray",
    "Beige", "Brown", "Cream", "Ivory", "Khaki", "Olive",
    "Burgundy", "Charcoal", "Camel", "Coral", "Cyan", "Fuchsia",
    "Gold", "Indigo", "Lavender", "Maroon", "Mustard", "Orange",
    "Peach", "Pink", "Purple", "Rose", "Salmon", "Silver",
    "Tan", "Teal", "Turquoise", "Yellow", "Other"
]

# Composition material names
COMPOSITION_MATERIALS = [
    "cotton", "polyester", "viscose", "spandex", "nylon",
    "rayon", "elastane", "lycra", "silk", "wool", "linen",
    "acrylic", "modal", "tencel", "bamboo"
]

# Supported image extensions
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff", ".tif"}

# ---------------------------------------------------------------------------
# Logging Setup
# ---------------------------------------------------------------------------
def setup_logging():
    """Configure application logging."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / "akshalens.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger("AkshaLens")


logger = setup_logging()

# ---------------------------------------------------------------------------
# Folder Auto-Creation
# ---------------------------------------------------------------------------
def ensure_folders():
    """Create all required application folders if they don't exist."""
    folders = [
        INPUT_DIR, PROCESSED_DIR, PROCESSED_JSON_DIR,
        REVIEWED_DIR, ERROR_DIR, OUTPUT_DIR,
        TEMPLATES_DIR, LOGS_DIR,
    ]
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
    logger.info("All application folders verified/created.")
