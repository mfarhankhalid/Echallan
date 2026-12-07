import cv2
from ultralytics import YOLO

model = YOLO(r"D:\Echallan\phone_detection\models\yolo11s.pt")

source_path = r"D:\Echallan\data\samples\output.jpg"  # Works for both images and videos

results = model.predict(
    source=source_path,
    classes=[67],
    conf=0.15,
    imgsz=1280,
    save=True,
    stream=True
)

is_image = source_path.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".webp"))

# WINDOW_NORMAL + WINDOW_KEEPRATIO locks the exact original aspect ratio
cv2.namedWindow("Phone Detection", cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
window_sized = False

for frame_idx, result in enumerate(results):
    if len(result.boxes) > 0:
        print(f"Frame {frame_idx}:")
        print("Confidence:", result.boxes.conf)
        print("Coordinates:", result.boxes.xyxy)

    annotated_frame = result.plot()

    # Automatically scale the window once to fit your screen without cropping or stretching
    if not window_sized:
        h, w = annotated_frame.shape[:2]
        max_w, max_h = 1280, 720  # Maximum window bounds to fit comfortably on a laptop/monitor
        scale = min(max_w / w, max_h / h, 1.0)  # Never enlarges small images; only shrinks huge ones
        cv2.resizeWindow("Phone Detection", int(w * scale), int(h * scale))
        window_sized = True

    cv2.imshow("Phone Detection", annotated_frame)

    if is_image:
        print("Image shown in original aspect ratio. Press any key in the window to close...")
        cv2.waitKey(0)
    else:
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cv2.destroyAllWindows()
