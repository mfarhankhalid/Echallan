
<<<<<<< HEAD
from pathlib import Path
from functools import lru_cache

=======
import cv2
from pathlib import Path
>>>>>>> 1af5106b977a6d162ad519cf5c4ad8d6c1bc4d56
from ultralytics import YOLO
from shared import config

<<<<<<< HEAD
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
=======

def detect_phone(video_path, conf=0.15):
    """
    Run phone detection on a video.
    Returns frame-wise detections and saves an annotated video.
    """

    model = YOLO(str(config.PHONE_MODEL_PATH))

    video_path = str(video_path)
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError(f"Unable to open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if fps <= 0:
        fps = 25.0

    output_dir = Path(config.OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"{Path(video_path).stem}_phone_annotated.mp4"

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(
        str(output_path), fourcc, fps, (width, height)
    )

    if not writer.isOpened():
        cap.release()
        raise ValueError("Unable to create annotated video.")

    detections = []
    frame_number = 0

    try:
        while True:
            success, frame = cap.read()

            if not success:
                break

            results = model.predict(
                source=frame,
                classes=[67],
                conf=conf,
                imgsz=1280,
                verbose=False
            )

            result = results[0]
            annotated_frame = result.plot()

            for box in result.boxes:
                detections.append({
                    "frame": frame_number,
                    "label": "phone",
                    "conf": round(float(box.conf.item()), 2),
                    "box": [
                        round(float(value), 2)
                        for value in box.xyxy[0].tolist()
                    ]
                })

            writer.write(annotated_frame)
            frame_number += 1

    finally:
        cap.release()
        writer.release()

    return {
        "detections": detections,
        "annotated_video": str(output_path),
        "total_frames": frame_number
    }
>>>>>>> 1af5106b977a6d162ad519cf5c4ad8d6c1bc4d56
