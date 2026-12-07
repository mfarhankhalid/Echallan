import os
import cv2
from ultralytics import YOLO

def show_original_aspect(win_name, frame, max_width=1280):
    h, w = frame.shape[:2]
    cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
    
    # Scale down display window proportionally only if larger than screen
    if w > max_width:
        scale = max_width / w
        cv2.resizeWindow(win_name, int(w * scale), int(h * scale))
    else:
        cv2.resizeWindow(win_name, w, h)
        
    cv2.imshow(win_name, frame)

model = YOLO(r"D:\Echallan\helmet_detection\models\helmet-11s.pt")
source = r"D:\Echallan\data\samples\output.jpg"

image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff"}
ext = os.path.splitext(str(source))[1].lower()

if ext in image_extensions:
    # --- IMAGE MODE ---
    results = model.predict(source=source, conf=0.4, save=True)
    
    for box in results[0].boxes:
        label = results[0].names[int(box.cls)]
        conf = round(float(box.conf), 2)
        print(f"Detected: {label} ({conf})")

    annotated_img = results[0].plot()
    show_original_aspect("Helmet Detection - Image", annotated_img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

else:
    # --- VIDEO / WEBCAM MODE ---
    results = model.predict(source=source, conf=0.4, save=True, stream=True)
    
    for frame_idx, r in enumerate(results):
        for box in r.boxes:
            label = r.names[int(box.cls)]
            conf = round(float(box.conf), 2)
            print(f"[Frame {frame_idx}] Detected: {label} ({conf})")

        annotated_frame = r.plot()
        show_original_aspect("Helmet Detection - Video", annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()
