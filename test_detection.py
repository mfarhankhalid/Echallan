
from helmet_detection.detect import detect_helmet
from phone_detection.detect import detect_phone


# ==========================================
# TEST HELMET DETECTION
# ==========================================

print("\n===== HELMET DETECTION TEST =====")

helmet_result = next(
    detect_helmet("data/samples/output.jpg")
)

print("Frame:", helmet_result["frame_index"])
print("Detections:", helmet_result["detections"])
print(
    "Annotated image shape:",
    helmet_result["annotated_frame"].shape
)



# ==========================================
# TEST PHONE DETECTION - FULL VIDEO
# ==========================================

print("\n===== PHONE VIDEO DETECTION TEST =====")

total_frames = 0
frames_with_phones = 0
total_phones = 0

for phone_result in detect_phone(
    "data/samples/test.mp4"
):

    total_frames += 1

    detections = phone_result["detections"]

    if detections:
        frames_with_phones += 1
        total_phones += len(detections)

        print(
            f"Frame {phone_result['frame_index']}: "
            f"{detections}"
        )

print("\n===== FINAL PHONE DETECTION SUMMARY =====")

print("Total frames processed:", total_frames)

print("Frames containing phones:", frames_with_phones)

print("Total phone detections:", total_phones)

print("\nPhone video testing completed!")
