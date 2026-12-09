
from pathlib import Path
from functools import lru_cache

from ultralytics import YOLO

from shared.config import (
    PHONE_MODEL_PATH,
    PHONE_CONFIDENCE,
    PHONE_IMAGE_SIZE
)


# ==========================================
# LOAD PHONE MODEL
# ==========================================

@lru_cache(maxsize=1)
def load_phone_model():

    model_path = Path(PHONE_MODEL_PATH)

    if not model_path.is_file():
        raise FileNotFoundError(
            f"Phone model not found: {model_path}"
        )

    return YOLO(str(model_path))


# ==========================================
# PHONE DETECTION FUNCTION
# ==========================================

def detect_phone(
    source_path,
    conf=PHONE_CONFIDENCE,
    imgsz=PHONE_IMAGE_SIZE
):
    """
    Detect mobile phones in an image or video.

    Returns one dictionary per processed frame.

    Each dictionary contains:
        source
        frame_index
        detections
        annotated_frame
    """

    source_path = Path(source_path)

    if not source_path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {source_path}"
        )

    model = load_phone_model()

    results = model.predict(
        source=str(source_path),
        classes=[67],
        conf=conf,
        imgsz=imgsz,
        save=False,
        stream=True
    )

    for frame_idx, result in enumerate(results):

        detections = []

        if result.boxes is not None:

            for box in result.boxes:

                class_id = int(box.cls[0])

                detection = {
                    "class_id": class_id,
                    "label": result.names[class_id],
                    "confidence": round(
                        float(box.conf[0]), 4
                    ),
                    "bbox": [
                        round(float(value), 2)
                        for value in box.xyxy[0].tolist()
                    ]
                }

                detections.append(detection)

        yield {
            "source": str(source_path),
            "frame_index": frame_idx,
            "detections": detections,
            "annotated_frame": result.plot()
        }
