import pandas as pd
import os

# Step 1: Load validated results

file_path = "outputs/final_validated_results.csv"

if not os.path.exists(file_path):

    raise FileNotFoundError(
        "Validated results file not found!"
    )

df = pd.read_csv(file_path)

# Step 2: Count total fields

total_fields = len(df)

# Step 3: Count review fields

review_fields = (
    df["Status"].astype(str).str.upper() == "REVIEW"
).sum()

# Step 4: Count approved fields

approved_fields = (
    df["Status"].astype(str).str.upper() == "APPROVED"
).sum()

# Step 5: Calculate percentages

if total_fields > 0:

    review_rate = (
        review_fields / total_fields
    ) * 100

    approved_rate = (
        approved_fields / total_fields
    ) * 100

else:

    review_rate = 0
    approved_rate = 0

# Step 6: Display results

print("\nHUMAN VERIFICATION ANALYSIS")

print("-----------------------------")

print("Total Fields:", total_fields)

print("Fields Requiring Review:", review_fields)

print("Approved Fields:", approved_fields)

print(
    "Human Verification Rate:",
    round(review_rate, 2),
    "%"
)

print(
    "Automatic Approval Rate:",
    round(approved_rate, 2),
    "%"
)

# Step 7: Create summary

summary = pd.DataFrame({

    "Metric": [
        "Total Fields",
        "Review Fields",
        "Approved Fields",
        "Human Verification Rate",
        "Automatic Approval Rate"
    ],

    "Value": [
        total_fields,
        review_fields,
        approved_fields,
        round(review_rate, 2),
        round(approved_rate, 2)
    ]

})

# Step 8: Save results

os.makedirs("outputs", exist_ok=True)

summary.to_csv(
    "outputs/human_verification_analysis.csv",
    index=False
)

print("\nHuman verification analysis completed!")

print(
    "Results saved: "
    "outputs/human_verification_analysis.csv"
)