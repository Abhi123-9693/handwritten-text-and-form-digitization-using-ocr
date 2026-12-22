
import cv2
import torch
import torch.nn as nn
import numpy as np
import os

# Step 1: Define CNN architecture
class DigitCNN(nn.Module):

    def __init__(self):

        super(DigitCNN, self).__init__()

        self.conv1 = nn.Conv2d(1, 32, 3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)

        self.pool = nn.MaxPool2d(2, 2)

        self.fc1 = nn.Linear(64 * 7 * 7, 128)
        self.fc2 = nn.Linear(128, 10)

        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.25)

    def forward(self, x):

        x = self.relu(self.conv1(x))
        x = self.pool(x)

        x = self.relu(self.conv2(x))
        x = self.pool(x)

        x = x.view(x.size(0), -1)

        x = self.relu(self.fc1(x))
        x = self.dropout(x)

        x = self.fc2(x)

        return x


# Step 2: Load trained model
device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

model = DigitCNN().to(device)

model.load_state_dict(
    torch.load(
        "cnn_model/digit_model.pth",
        map_location=device
    )
)

model.eval()

print("Trained CNN model loaded successfully!")


# Step 3: Prepare digit image

# Improved MNIST-style digit preprocessing
def prepare_digit(crop):

    # Find actual handwritten pixels
    points = cv2.findNonZero(crop)

    if points is None:
        raise ValueError("Empty digit image")

    x, y, w, h = cv2.boundingRect(points)

    crop = crop[y:y+h, x:x+w]

    # Add padding around digit
    padding = 5

    crop = cv2.copyMakeBorder(
        crop,
        padding,
        padding,
        padding,
        padding,
        cv2.BORDER_CONSTANT,
        value=0
    )

    # Resize while maintaining aspect ratio
    h, w = crop.shape

    scale = 20.0 / max(h, w)

    new_w = max(1, int(w * scale))
    new_h = max(1, int(h * scale))

    resized = cv2.resize(
        crop,
        (new_w, new_h),
        interpolation=cv2.INTER_AREA
    )

    # Create 28x28 canvas
    canvas = np.zeros(
        (28, 28),
        dtype=np.uint8
    )

    x_offset = (28 - new_w) // 2
    y_offset = (28 - new_h) // 2

    canvas[
        y_offset:y_offset+new_h,
        x_offset:x_offset+new_w
    ] = resized

    # Center digit using center of mass
    moments = cv2.moments(canvas)

    if moments["m00"] > 0:

        cx = moments["m10"] / moments["m00"]
        cy = moments["m01"] / moments["m00"]

        shift_x = int(round(13.5 - cx))
        shift_y = int(round(13.5 - cy))

        matrix = np.float32([
            [1, 0, shift_x],
            [0, 1, shift_y]
        ])

        canvas = cv2.warpAffine(
            canvas,
            matrix,
            (28, 28),
            borderValue=0
        )

    # MNIST normalization
    image_tensor = torch.tensor(
        canvas,
        dtype=torch.float32
    ).unsqueeze(0).unsqueeze(0) / 255.0

    image_tensor = (
        image_tensor - 0.1307
    ) / 0.3081

    return image_tensor.to(device)




# Step 4: Segment and recognize digits
def recognize_field(field_name):

    image_path = (
        "dataset/processed_forms/extracted_fields/"
        + field_name + ".png"
    )

    image = cv2.imread(
        image_path,
        cv2.IMREAD_GRAYSCALE
    )

    if image is None:
        print("Field image not found:", image_path)
        return ""

    # Convert handwriting into white pixels
    _, binary = cv2.threshold(
        image,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    # Improve handwritten digit detection

    # Do not use MORPH_OPEN because it can
    # remove thin handwritten strokes.

    # Check detected white pixels
    print("Image dimensions:", binary.shape)

    print(
     "White pixels detected:",
      cv2.countNonZero(binary)
)

    # Save binary image for debugging
    os.makedirs("outputs/cnn_debug", exist_ok=True)
   
    cv2.imwrite(
    f"outputs/cnn_debug/{field_name}_binary.png",
    binary
)


   



    # Step A: Calculate vertical projection
    column_pixels = np.sum(
        binary > 0,
        axis=0
    )

    # Find columns containing handwriting
    active_columns = np.where(
        column_pixels > 0
    )[0]

    # Step B: Group nearby columns
    groups = []

    if len(active_columns) > 0:

        start = active_columns[0]
        previous = active_columns[0]

        max_gap = 3

        for current in active_columns[1:]:

            if current - previous > max_gap + 1:

                groups.append((start, previous))

                start = current

            previous = current

        groups.append((start, previous))

    # Step C: Extract digit regions
    digit_crops = []

    for x1, x2 in groups:

        crop = binary[:, x1:x2 + 1]

        # Find actual vertical boundaries
        rows = np.where(
            np.sum(crop > 0, axis=1) > 0
        )[0]

        if len(rows) == 0:
            continue

        y1 = rows[0]
        y2 = rows[-1]

        digit_crop = binary[y1:y2 + 1, x1:x2 + 1]

        h, w = digit_crop.shape

        # Ignore very small noise
        if h < 10 or w < 3:
            continue

        digit_crops.append(
            (x1, y1, x2 - x1 + 1, h, digit_crop)
        )

    # Step D: Sort digits from left to right
    digit_crops.sort(key=lambda item: item[0])

    print("\nField:", field_name)

    confidence_scores = []

    display = cv2.cvtColor(
        image,
        cv2.COLOR_GRAY2BGR
    )

    # Step E: Predict each digit
    digit_predictions = []
    confidence_scores = []
    for index, (x, y, w, h, crop) in enumerate(digit_crops):

        digit_tensor = prepare_digit(crop)

        with torch.no_grad():

            output = model(digit_tensor)

            probabilities = torch.softmax(
                output,
                dim=1
            ) 

            confidence, predictions = torch.max(
               probabilities,
               dim=1
            )

            # Display top 3 predictions
            top_values, top_indices = torch.topk(
               probabilities,
               k=3,
               dim=1
            )

            print("Top 3 predictions:")

            for i in range(3):

                print(
                    "Digit:",
                    top_indices[0][i].item(),
                    "Confidence:",
                    round(top_values[0][i].item(), 3)
                )




        predicted_digit = predictions.item()

        confidence_value = confidence.item()

        digit_predictions.append(str(predicted_digit))
        confidence_scores.append(confidence_value)
        # Save individual digit for inspection
        cv2.imwrite(
            f"outputs/cnn_debug/{field_name}_digit_{index+1}.png",
            crop
        )

        print(
            f"Digit {index + 1}: {predicted_digit} "
            f"| Confidence: {confidence_value:.3f}"
        )

        # Draw rectangle around each digit
        cv2.rectangle(
            display,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

    result = "".join(digit_predictions)

    print("Total digits detected:", len(digit_crops))

    print("Final predicted value:", result)

    # Save segmentation image
    os.makedirs(
        "outputs/cnn_debug",
        exist_ok=True
    )

    cv2.imwrite(
        f"outputs/cnn_debug/{field_name}_segmented.png",
        display
    )

    average_confidence = (
    sum(confidence_scores) / len(confidence_scores)
    if confidence_scores else 0.0
    )

    return result, average_confidence


# Step 5: Recognize Roll Number and Marks

# Recognize Roll Number and Marks

roll_number, roll_confidence = recognize_field(
    "roll_number"
)

marks, marks_confidence = recognize_field(
    "marks"
)

print("\nCNN DIGIT RECOGNITION RESULTS")

print("Roll Number:", roll_number)
print("Roll Confidence:", round(roll_confidence, 3))

print("Marks:", marks)
print("Marks Confidence:", round(marks_confidence, 3))

# Save CNN results
import pandas as pd

cnn_results = pd.DataFrame([
    {
        "Field": "roll_number",
        "Extracted_Text": roll_number,
        "Confidence": round(roll_confidence, 3)
    },
    {
        "Field": "marks",
        "Extracted_Text": marks,
        "Confidence": round(marks_confidence, 3)
    }
])

os.makedirs("outputs", exist_ok=True)

cnn_results.to_csv(
    "outputs/cnn_results.csv",
    index=False
)

print("\nCNN results saved successfully!")
