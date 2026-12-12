import os
from pathlib import Path

# Get the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent
ROOT = BASE_DIR  # <--- ADD THIS LINE to fix the UI error

# Paths to models
HELMET_MODEL_PATH = os.path.join(BASE_DIR, "helmet_detection", "models", "best.pt")
PHONE_MODEL_PATH = os.path.join(BASE_DIR, "phone_detection", "models", "best.pt")

# Folders
SAMPLES_DIR = os.path.join(BASE_DIR, "data", "samples")
LOCAL_DATA_DIR = os.path.join(BASE_DIR, "data", "local")
LOCAL_DIR = LOCAL_DATA_DIR  # <--- ADD THIS LINE too, in case the UI needs it
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

# Make sure outputs folder exists
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# Default settings for YOLO
CONF_THRESHOLD = 0.4
IOU_THRESHOLD = 0.5