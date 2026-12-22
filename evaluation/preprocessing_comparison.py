import cv2
import os
import pandas as pd

# Step 1: Input image
image_path = "dataset/raw_forms/form_001.png"

# Step 2: Output directory
output_dir = "outputs/preprocessing_comparison"

os.makedirs(output_dir, exist_ok=True)

# Step 3: Read original image
image = cv2.imread(image_path)

if image is None:
    raise FileNotFoundError(
        "Input form image not found!"
    )

print("Original image loaded successfully!")

# Step 4: Grayscale
gray = cv2.cvtColor(
    image,
    cv2.COLOR_BGR2GRAY
)

# Step 5: Otsu Thresholding
_, otsu = cv2.threshold(
    gray,
    0,
    255,
    cv2.THRESH_BINARY + cv2.THRESH_OTSU
)

# Step 6: Adaptive Thresholding
adaptive = cv2.adaptiveThreshold(
    gray,
    255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    31,
    10
)

# Step 7: Deskewing

def deskew_image(img):

    inverted = cv2.bitwise_not(img)

    coords = cv2.findNonZero(inverted)

    if coords is None:
        return img

    angle = cv2.minAreaRect(coords)[-1]

    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    height, width = img.shape

    center = (width // 2, height // 2)

    matrix = cv2.getRotationMatrix2D(
        center,
        angle,
        1.0
    )

    corrected = cv2.warpAffine(
        img,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=255
    )

    return corrected


deskewed = deskew_image(otsu)

# Step 8: Save all images

images = {
    "original": image,
    "grayscale": gray,
    "otsu_threshold": otsu,
    "adaptive_threshold": adaptive,
    "deskewed": deskewed
}

for name, img in images.items():

    save_path = os.path.join(
        output_dir,
        name + ".png"
    )

    cv2.imwrite(save_path, img)

    print(name, "saved successfully!")

# Step 9: Calculate image statistics

results = []

for name, img in images.items():

    if len(img.shape) == 3:

        gray_img = cv2.cvtColor(
            img,
            cv2.COLOR_BGR2GRAY
        )

    else:

        gray_img = img

    results.append({

        "Technique": name,

        "Image_Height": gray_img.shape[0],

        "Image_Width": gray_img.shape[1],

        "Mean_Brightness": round(
            float(gray_img.mean()), 2
        ),

        "Black_Pixel_Percentage": round(
            float((gray_img < 128).mean() * 100),
            2
        )

    })

# Step 10: Save comparison table

comparison_df = pd.DataFrame(results)

comparison_df.to_csv(
    "outputs/preprocessing_comparison.csv",
    index=False
)

print("\nPREPROCESSING COMPARISON")

print(comparison_df.to_string(index=False))

print("\nPreprocessing comparison completed!")