from ultralytics import YOLO
import cv2

model = YOLO("helmet-11x.pt")
results = model.predict(source="rider.jpg", conf=0.4, save=True)

# Print what was found
for box in results[0].boxes:
    print(results[0].names[int(box.cls)], round(float(box.conf), 2))

# Show the result (press any key to close the window)
cv2.imshow("Helmet Detection", results[0].plot())
cv2.waitKey(0)
cv2.destroyAllWindows()