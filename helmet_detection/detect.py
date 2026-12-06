import os
import cv2
from ultralytics import YOLO

# Load your trained model
model = YOLO("D:\Echallan\helmet_detection\models\helmet-11s.pt")

# Change this to either an image path ("rider.jpg") or a video path ("traffic.mp4")
# You can also use 0 for live webcam
source = r"D:\Echallan\data\samples\test.mp4"

# Common image extensions
image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff"}
ext = os.path.splitext(str(source))[1].lower()

if ext in image_extensions:
    # --- IMAGE MODE ---
    results = model.predict(source=source, conf=0.4, save=True)

    # Print detections
    for box in results[0].boxes:
        label = results[0].names[int(box.cls)]
        conf = round(float(box.conf), 2)
        print(f"Detected: {label} ({conf})")

    # Show result (press any key to close)
    cv2.imshow("Helmet Detection - Image", results[0].plot())
    cv2.waitKey(0)
    cv2.destroyAllWindows()

else:
    # --- VIDEO / WEBCAM MODE ---
    # stream=True prevents Out-Of-Memory (OOM) errors on long videos
    results = model.predict(source=source, conf=0.4, save=True, stream=True)

    for frame_idx, r in enumerate(results):
        # Print detections per frame
        for box in r.boxes:
            label = r.names[int(box.cls)]
            conf = round(float(box.conf), 2)
            print(f"[Frame {frame_idx}] Detected: {label} ({conf})")

        # Show video frame by frame
        cv2.imshow("Helmet Detection - Video", r.plot())

        # Press 'q' to stop the video early (1ms delay per frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()
