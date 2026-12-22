
import easyocr
import cv2
import os
import pandas as pd

# Step 1: Initialize EasyOCR
print("Loading OCR model...")

reader = easyocr.Reader(['en'], gpu=False)

print("OCR model loaded successfully!")

# Step 2: Define paths
input_folder = "dataset/processed_forms/extracted_fields"
output_folder = "outputs/ocr_debug"

os.makedirs(output_folder, exist_ok=True)

# Step 3: Define fields
field_names = [
    "student_name",
    "roll_number",
    "marks",
    "date"
]

# Step 4: Store results
results = []

# Step 5: Process each field
for field in field_names:

    image_path = os.path.join(
        input_folder,
        field + ".png"
    )

    image = cv2.imread(image_path)

    if image is None:
        print("Image not found:", image_path)
        continue

    # Convert to grayscale
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Increase image size
    enlarged = cv2.resize(
        gray,
        None,
        fx=3,
        fy=3,
        interpolation=cv2.INTER_CUBIC
    )

    # Improve contrast
    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(enlarged)

    # Apply adaptive thresholding
    binary = cv2.adaptiveThreshold(
        enhanced,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10
    )

    # Save enhanced field image
    cv2.imwrite(
        os.path.join(
            output_folder,
            field + "_enhanced.png"
        ),
        enhanced
    )

    # Character restrictions
    if field == "student_name":
        allowlist = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "

    elif field == "date":
        allowlist = "0123456789/-"

    else:
        allowlist = "0123456789"

    # Try both enhanced and binary images
    candidates = []

    for processed_image in [enhanced, binary]:

        detections = reader.readtext(
            processed_image,
            allowlist=allowlist,
            detail=1,
            paragraph=False
        )

        for detection in detections:

            text = detection[1]
            confidence = detection[2]

            if text.strip():
                candidates.append(
                    (text.strip(), confidence)
                )

    # Select highest-confidence detection
    if candidates:

        best_text, best_confidence = max(
            candidates,
            key=lambda item: item[1]
        )

    else:

        best_text = ""
        best_confidence = 0.0

    # Store results
    results.append({
        "Field": field,
        "Extracted_Text": best_text,
        "Confidence": round(best_confidence, 3),
        "Review_Required": best_confidence < 0.60
    })

    print("\nField:", field)
    print("Detected:", best_text)
    print("Confidence:", round(best_confidence, 3))

# Step 6: Export results
df = pd.DataFrame(results)

df.to_csv(
    "outputs/ocr_results.csv",
    index=False
)

print("\nFINAL OCR RESULTS")
print(df.to_string(index=False))

print("\nOCR processing completed!")
print("CSV saved in outputs/ocr_results.csv")

