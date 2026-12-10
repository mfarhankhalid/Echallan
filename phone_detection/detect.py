
import cv2
from pathlib import Path
from ultralytics import YOLO
from shared import config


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
