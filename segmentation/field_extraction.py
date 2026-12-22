
import cv2
import os
import sys
import matplotlib
if "--no-show" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Step 1: Define input and output paths

input_path = "dataset/processed_forms/final_processed.png"

output_folder = "dataset/processed_forms/extracted_fields"

os.makedirs(output_folder, exist_ok=True)

# Step 2: Read processed image

image = cv2.imread(input_path)

if image is None:
    raise FileNotFoundError("Processed image not found!")

print("Processed image loaded successfully!")

# Step 3: Convert image into grayscale

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Step 4: Apply thresholding

_, binary = cv2.threshold(
    gray,
    0,
    255,
    cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
)

# Step 5: Find contours

contours, hierarchy = cv2.findContours(
    binary,
    cv2.RETR_LIST,
    cv2.CHAIN_APPROX_SIMPLE
)

print("Total contours detected:", len(contours))

# Step 6: Detect rectangular field boxes

field_boxes = []

for contour in contours:

    x, y, w, h = cv2.boundingRect(contour)

    # Filter rectangular field boxes by size and position

    if (
        250 < x < 400
        and 500 < w < 850
        and 30 < h < 100
    ):

        field_boxes.append((x, y, w, h))

# Step 7: Sort boxes from top to bottom

field_boxes.sort(key=lambda box: box[1])

# Step 8: Remove duplicate contours

unique_boxes = []

for box in field_boxes:

    x, y, w, h = box

    if not unique_boxes:
        unique_boxes.append(box)

    else:

        previous_y = unique_boxes[-1][1]

        if abs(y - previous_y) > 10:
            unique_boxes.append(box)

# Step 9: Define field names

field_names = [
    "student_name",
    "roll_number",
    "marks",
    "date",
    "signature"
]

# Step 10: Check detected fields

print("Unique field boxes detected:", len(unique_boxes))

if len(unique_boxes) != 5:
    raise ValueError(
        "Expected 5 fields, but detected "
        + str(len(unique_boxes))
        + ". Check the input image."
    )

# Step 11: Extract individual fields

display_image = image.copy()

extracted_images = []

for name, box in zip(field_names, unique_boxes):

    x, y, w, h = box

    # Remove rectangular borders from crop

    padding = 6

    crop = image[
        y + padding:y + h - padding,
        x + padding:x + w - padding
    ]

    # Save extracted field

    output_path = os.path.join(
        output_folder,
        name + ".png"
    )

    cv2.imwrite(output_path, crop)

    extracted_images.append((name, crop))

    # Draw rectangle around detected field

    cv2.rectangle(
        display_image,
        (x, y),
        (x + w, y + h),
        (0, 255, 0),
        3
    )

    cv2.putText(
        display_image,
        name,
        (x, y - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 0, 255),
        2
    )

    print("Extracted:", name)

# Step 12: Display detected fields

plt.figure(figsize=(14, 8))

plt.subplot(2, 3, 1)
plt.imshow(cv2.cvtColor(display_image, cv2.COLOR_BGR2RGB))
plt.title("Detected Field Boxes")
plt.axis("off")

for i, (name, crop) in enumerate(extracted_images):

    plt.subplot(2, 3, i + 2)

    plt.imshow(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))

    plt.title(name.replace("_", " ").title())

    plt.axis("off")

plt.tight_layout()
if "--no-show" not in sys.argv:
    plt.show()
plt.close()

print("Field segmentation completed successfully!")
print("All extracted fields saved in:", output_folder)
