import os
import cv2
from ultralytics import YOLO
from shared import config

# Load the helmet model
model = YOLO(config.HELMET_MODEL_PATH)

# Load the stock YOLO model for the Rider Check (Motorcycle detection)
# It will automatically download yolo11s.pt if you don't have it
rider_check_model = YOLO("yolo11s.pt") 

def detect_helmet(image_path, conf=config.CONF_THRESHOLD):
    """
    Runs helmet detection on a single image.
    Only checks for helmets if a motorcycle is detected (Rider Check).
    """
    if not os.path.exists(image_path):
        print(f"Error: Could not find image at {image_path}")
        return []

    # 1. RIDER CHECK: Is there a motorcycle in this image?
    rider_results = rider_check_model.predict(source=image_path, classes=[3], conf=0.4, verbose=False)
    
    # If no motorcycle is found, stop and return empty (ignores pedestrians/trains)
    if len(rider_results[0].boxes) == 0:
        print("No motorcycle detected. Skipping helmet check.")
        return []

    # 2. HELMET CHECK: Run the helmet model
    results = model.predict(
        source=image_path,
        conf=conf,
        iou=config.IOU_THRESHOLD,
        save=True,
        project=config.OUTPUT_DIR,
        name="helmet_run",
        exist_ok=True,
        verbose=False,
        stream=True
    )

    detections = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0].item())
            class_name = result.names[class_id].strip()
            confidence = round(float(box.conf[0].item()), 2)
            
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            bbox = [round(x1), round(y1), round(x2), round(y2)]

            detections.append({
                "label": class_name,
                "conf": confidence,
                "box": bbox
            })

    return detections

def detect_helmet_video(video_path, conf=config.CONF_THRESHOLD):
    """
    Processes video using tracking. Only counts violations if they persist for 5+ frames.
    """
    print(f"Processing video: {video_path}")
    
        # tracker="bytetrack.yaml" is built into ultralytics
    results = model.track(
        source=video_path, 
        conf=conf, 
        iou=config.IOU_THRESHOLD, 
        persist=True, 
        tracker="bytetrack.yaml",
        verbose=False,
        stream=True  # <--- ADD THIS LINE
    )

    violation_counts = {}
    
    for result in results:
        if result.boxes.id is None:
            continue 
            
        boxes = result.boxes
        for i, track_id in enumerate(boxes.id.int().tolist()):
            class_id = int(boxes.cls[i].item())
            class_name = result.names[class_id].strip()
            
            if "Without" in class_name or "no_helmet" in class_name:
                violation_counts[track_id] = violation_counts.get(track_id, 0) + 1
            else:
                violation_counts[track_id] = 0

    # Filter and format for UI
    final_results = []
    for tid, count in violation_counts.items():
        if count >= 5:
            final_results.append({
                "track_id": tid,
                "violation_frames": count,
                "label": "no_helmet"
            })
    
    print(f"Video processed. Found {len(final_results)} confirmed violations.")
    return final_results

# Test block
if __name__ == "__main__":
    test_file = "data/samples/test.mp4"
    if os.path.exists(test_file):
        print(detect_helmet_video(test_file))