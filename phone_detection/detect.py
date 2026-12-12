import os
from functools import lru_cache
from ultralytics import YOLO
from shared import config

# Load the model only once and cache it in memory to save RAM
@lru_cache(maxsize=1)
def load_phone_model():
    model_path = config.PHONE_MODEL_PATH
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Phone model not found: {model_path}")
    return YOLO(str(model_path))


def detect_phone(image_path, conf=config.CONF_THRESHOLD):
    """
    Runs phone detection on a single image.
    Returns a list of dictionaries.
    """
    if not os.path.exists(image_path):
        print(f"Error: Could not find image at {image_path}")
        return []

    model = load_phone_model()

    results = model.predict(
        source=image_path,
        conf=conf,
        iou=config.IOU_THRESHOLD,
        save=True,
        project=config.OUTPUT_DIR,
        name="phone_run",
        exist_ok=True,
        verbose=False,
        stream=True
    )

    detections = []

    for result in results:
        if result.boxes is None:
            continue
            
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            class_name = result.names[class_id].strip().lower()
            
            # Only keep detections that are actually phones
            if "phone" in class_name:
                confidence = round(float(box.conf[0].item()), 2)
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                bbox = [round(x1), round(y1), round(x2), round(y2)]

                detections.append({
                    "label": "phone",
                    "conf": confidence,
                    "box": bbox
                })

    return detections


def detect_phone_video(video_path, conf=config.CONF_THRESHOLD):
    """
    Processes video using tracking. Only counts phone violations if they persist for 5+ frames.
    """
    print(f"Processing phone video: {video_path}")
    
    if not os.path.exists(video_path):
        print(f"Error: Could not find video at {video_path}")
        return []

    model = load_phone_model()
    
    results = model.track(
        source=video_path, 
        conf=conf, 
        iou=config.IOU_THRESHOLD, 
        persist=True, 
        tracker="bytetrack.yaml",
        verbose=False,
        stream=True
    )

    violation_counts = {}
    
    for result in results:
        if result.boxes is None or result.boxes.id is None:
            continue 
            
        boxes = result.boxes
        for i, track_id in enumerate(boxes.id.int().tolist()):
            class_id = int(boxes.cls[i].item())
            class_name = result.names[class_id].strip().lower()
            
            if "phone" in class_name:
                violation_counts[track_id] = violation_counts.get(track_id, 0) + 1
            else:
                violation_counts[track_id] = 0

    final_results = []
    for tid, count in violation_counts.items():
        if count >= 5:
            final_results.append({
                "track_id": tid,
                "violation_frames": count,
                "label": "phone_use"
            })
    
    print(f"Video processed. Found {len(final_results)} confirmed phone violations.")
    return final_results