
<<<<<<< HEAD
=======
import os
>>>>>>> 1af5106b977a6d162ad519cf5c4ad8d6c1bc4d56
from pathlib import Path

# ==========================================
# PROJECT ROOT DIRECTORY
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

<<<<<<< HEAD
# ==========================================
# MODEL DIRECTORIES
# ==========================================
=======
# Paths to models
HELMET_MODEL_PATH = os.path.join(
    BASE_DIR, "helmet_detection", "models", "best.pt"
)

PHONE_MODEL_PATH = os.path.join(
    BASE_DIR, "phone_detection", "models", "yolo11s.pt"
)
>>>>>>> 1af5106b977a6d162ad519cf5c4ad8d6c1bc4d56

HELMET_MODEL_DIR = BASE_DIR / "helmet_detection" / "models"

PHONE_MODEL_DIR = BASE_DIR / "phone_detection" / "models"

<<<<<<< HEAD
# ==========================================
# MODEL FILE PATHS
# ==========================================

HELMET_MODEL_PATH = HELMET_MODEL_DIR / "best.pt"

PHONE_MODEL_PATH = PHONE_MODEL_DIR / "yolo11s.pt"

# ==========================================
# DATA DIRECTORIES
# ==========================================

DATA_DIR = BASE_DIR / "data"

SAMPLE_DIR = DATA_DIR / "samples"

# ==========================================
# OUTPUT DIRECTORIES
# ==========================================

OUTPUT_DIR = BASE_DIR / "outputs"

HELMET_OUTPUT_DIR = OUTPUT_DIR / "helmet"

PHONE_OUTPUT_DIR = OUTPUT_DIR / "phone"

# ==========================================
# DETECTION SETTINGS
# ==========================================

HELMET_CONFIDENCE = 0.40
IMAGE_SIZE = 640

PHONE_CONFIDENCE = 0.15
PHONE_IMAGE_SIZE = 1280



# ==========================================
# DIRECTORY INITIALIZATION
# ==========================================

for directory in [
    OUTPUT_DIR,
    HELMET_OUTPUT_DIR,
    PHONE_OUTPUT_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)


# ==========================================
# MODEL VALIDATION
# ==========================================

def validate_model_paths():

    models = {
        "Helmet Model": HELMET_MODEL_PATH,
        "Phone Model": PHONE_MODEL_PATH
    }

    for name, path in models.items():

        if path.exists():
            print(f"[OK] {name}: {path}")

        else:
            print(f"[ERROR] {name} not found: {path}")


if __name__ == "__main__":
    validate_model_paths()
=======
# Default settings for YOLO
CONF_THRESHOLD = 0.4
IOU_THRESHOLD = 0.5
>>>>>>> 1af5106b977a6d162ad519cf5c4ad8d6c1bc4d56
