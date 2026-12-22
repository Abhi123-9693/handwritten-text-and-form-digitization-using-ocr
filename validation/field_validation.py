
import pandas as pd
import os
import re

# Step 1: Define input files

ocr_file = "outputs/ocr_results.csv"
cnn_file = "outputs/cnn_results.csv"

# Step 2: Check input files

if not os.path.exists(ocr_file):
    raise FileNotFoundError(
        "OCR results not found. Run OCR first."
    )

if not os.path.exists(cnn_file):
    raise FileNotFoundError(
        "CNN results not found. Run CNN prediction first."
    )

# Step 3: Read CSV files

ocr_data = pd.read_csv(ocr_file)
cnn_data = pd.read_csv(
    cnn_file,
    dtype={"Extracted_Text": str}
)

# Step 4: Create combined dictionary

records = {}

for _, row in ocr_data.iterrows():

    field = row["Field"]

    records[field] = {
        "value": str(row["Extracted_Text"]),
        "confidence": float(row["Confidence"])
    }

for _, row in cnn_data.iterrows():

    field = row["Field"]

    records[field] = {
        "value": str(row["Extracted_Text"]),
        "confidence": float(row["Confidence"])
    }

# Step 5: Define validation function

def validate_field(field, value):

    value = value.strip()

    if not value:
        return False, "Empty field"

    if field == "student_name":

        if not re.fullmatch(
            r"[A-Za-z ]+",
            value
        ):
            return False, "Invalid name format"

    elif field == "roll_number":

        if not value.isdigit():
            return False, "Roll number must contain digits only"

    elif field == "marks":

        if not value.isdigit():
            return False, "Marks must contain digits only"

        if not 0 <= int(value) <= 100:
            return False, "Marks must be between 0 and 100"

    elif field == "date":

        if not re.fullmatch(
            r"\d{1,2}[-/]\d{1,2}[-/]\d{4}",
            value
        ):
            return False, "Invalid date format"

        from datetime import datetime

        parsed = None

        for fmt in ("%d-%m-%Y", "%d/%m/%Y"):

            try:
                parsed = datetime.strptime(value, fmt)
                break

            except ValueError:
                continue

        if parsed is None:
            return False, "Invalid calendar date"

    return True, "Valid"


# Step 6: Set confidence threshold

CONFIDENCE_THRESHOLD = 0.60

# Step 7: Validate all fields

final_results = []

for field in [
    "student_name",
    "roll_number",
    "marks",
    "date"
]:

    data = records.get(
        field,
        {"value": "", "confidence": 0.0}
    )

    value = data["value"]
    confidence = data["confidence"]

    valid, message = validate_field(
        field,
        value
    )

    # Check confidence
    if not valid:

        status = "REVIEW"

    elif confidence < CONFIDENCE_THRESHOLD:

        status = "REVIEW"

        message = "Low confidence - verification required"

    else:

        status = "APPROVED"

        message = "Valid and confidence acceptable"

    final_results.append({

        "Field": field,

        "Extracted_Value": value,

        "Confidence": confidence,

        "Validation": message,

        "Status": status

    })

# Step 8: Create DataFrame

final_df = pd.DataFrame(final_results)

# Step 9: Display results

print("\nFINAL FIELD VALIDATION RESULTS")

print(final_df.to_string(index=False))

# Step 10: Export CSV

os.makedirs("outputs", exist_ok=True)

final_df.to_csv(
    "outputs/final_validated_results.csv",
    index=False
)

# Step 11: Export Excel

final_df.to_excel(
    "outputs/final_validated_results.xlsx",
    index=False
)

print("\nValidation completed successfully!")

print("CSV saved: outputs/final_validated_results.csv")

print("Excel saved: outputs/final_validated_results.xlsx")
