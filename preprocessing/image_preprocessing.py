
import cv2
import numpy as np
import os
import sys
import matplotlib
if "--no-show" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Step 1: Define image paths
input_path = "dataset/raw_forms/form_001.png"

output_folder = "dataset/processed_forms"
os.makedirs(output_folder, exist_ok=True)

# Step 2: Read the original image
image = cv2.imread(input_path)

if image is None:
    raise FileNotFoundError("Input image not found!")

print("Original image loaded successfully!")

# Step 3: Convert image into grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Step 4: Remove noise using Gaussian Blur
blurred = cv2.GaussianBlur(gray, (5, 5), 0)

# Step 5: Apply Otsu Thresholding
_, binary = cv2.threshold(
    blurred,
    0,
    255,
    cv2.THRESH_BINARY + cv2.THRESH_OTSU
)

# Step 6: Detect document tilt for deskewing
inverted = cv2.bitwise_not(binary)

coordinates = np.column_stack(np.where(inverted > 0))

if len(coordinates) > 0:

    angle = cv2.minAreaRect(
        coordinates.astype(np.float32)
    )[-1]

    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    # Step 7: Rotate image to correct the tilt
    (h, w) = gray.shape

    center = (w // 2, h // 2)

    rotation_matrix = cv2.getRotationMatrix2D(
        center,
        angle,
        1.0
    )

    deskewed = cv2.warpAffine(
        gray,
        rotation_matrix,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=255
    )

else:
    deskewed = gray

# Step 8: Apply final thresholding
_, final_image = cv2.threshold(
    deskewed,
    0,
    255,
    cv2.THRESH_BINARY + cv2.THRESH_OTSU
)

# Step 9: Save processed images
cv2.imwrite(
    os.path.join(output_folder, "grayscale.png"),
    gray
)

cv2.imwrite(
    os.path.join(output_folder, "denoised.png"),
    blurred
)

cv2.imwrite(
    os.path.join(output_folder, "threshold.png"),
    binary
)

cv2.imwrite(
    os.path.join(output_folder, "final_processed.png"),
    final_image
)

print("Image preprocessing completed successfully!")
print("Detected correction angle:", angle if len(coordinates) > 0 else 0)
print("Processed images saved in:", output_folder)

# Step 10: Display preprocessing results
images = [
    image,
    gray,
    blurred,
    binary,
    final_image
]

titles = [
    "Original Image",
    "Grayscale Image",
    "Noise Removed",
    "Thresholding",
    "Final Processed Image"
]

plt.figure(figsize=(15, 8))

for i in range(5):
    plt.subplot(2, 3, i + 1)

    if i == 0:
        plt.imshow(cv2.cvtColor(images[i], cv2.COLOR_BGR2RGB))
    else:
        plt.imshow(images[i], cmap="gray")

    plt.title(titles[i])
    plt.axis("off")

plt.tight_layout()
if "--no-show" not in sys.argv:
    plt.show()
plt.close()
