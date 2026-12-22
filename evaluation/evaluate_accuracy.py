import pandas as pd
import os

# Step 1: Load Ground Truth
ground_truth = pd.read_csv(
    "evaluation/ground_truth.csv",
    dtype=str
)

# Step 2: Load OCR Results
ocr_data = pd.read_csv(
    "outputs/ocr_results.csv",
    dtype=str
)

# Step 3: Load CNN Results
cnn_data = pd.read_csv(
    "outputs/cnn_results.csv",
    dtype=str
)

# Step 4: Create prediction dictionary
predictions = {}

for _, row in ocr_data.iterrows():

    field = row["Field"]

    predictions[field] = row["Extracted_Text"]

for _, row in cnn_data.iterrows():

    field = row["Field"]

    predictions[field] = row["Extracted_Text"]


# Step 5: Define comparison function
def normalize(value):

    return str(value).strip().upper()


# Step 6: Compare actual and predicted values

results = []

fields = [
    "student_name",
    "roll_number",
    "marks",
    "date"
]

for field in fields:

    actual = ground_truth.iloc[0][field]

    predicted = predictions.get(field, "")

    actual = normalize(actual)

    predicted = normalize(predicted)

    correct = actual == predicted

    accuracy = 100 if correct else 0

    results.append({

        "Field": field,

        "Actual_Value": actual,

        "Predicted_Value": predicted,

        "Correct": correct,

        "Accuracy_Percentage": accuracy

    })


# Step 7: Create results DataFrame

results_df = pd.DataFrame(results)

# Step 8: Calculate overall accuracy

correct_fields = results_df["Correct"].sum()

total_fields = len(results_df)

overall_accuracy = (
    correct_fields / total_fields
) * 100


# Step 9: Display results

print("\nFIELD LEVEL ACCURACY RESULTS")

print(results_df.to_string(index=False))

print("\nOVERALL ACCURACY")

print(f"Correct Fields: {correct_fields}/{total_fields}")

print(f"Overall Accuracy: {overall_accuracy:.2f}%")


# Step 10: Save evaluation results

os.makedirs("outputs", exist_ok=True)

results_df.to_csv(
    "outputs/accuracy_results.csv",
    index=False
)

print("\nAccuracy results saved successfully!")

print("File: outputs/accuracy_results.csv")