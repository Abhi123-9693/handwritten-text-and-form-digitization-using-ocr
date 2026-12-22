import pandas as pd
import os

# Step 1: Load Ground Truth

ground_truth = pd.read_csv(
    "evaluation/ground_truth.csv",
    dtype=str
)

# Step 2: Load Predicted Results

predictions = pd.read_csv(
    "outputs/final_validated_results.csv",
    dtype=str
)

# Step 3: Normalize values

def normalize(value):

    return str(value).strip().upper()


# Step 4: Create failure analysis

results = []

for _, actual_row in ground_truth.iterrows():

    for _, predicted_row in predictions.iterrows():

        field = predicted_row["Field"]

        if field not in actual_row:

            continue

        actual = normalize(actual_row[field])

        predicted = normalize(
            predicted_row["Extracted_Value"]
        )

        if actual == predicted:

            status = "CORRECT"

        else:

            status = "INCORRECT"

        results.append({

            "Field": field,

            "Actual_Value": actual,

            "Predicted_Value": predicted,

            "Confidence": predicted_row["Confidence"],

            "Recognition_Status": status,

            "Possible_Failure_Reason": ""

        })


# Step 5: Create DataFrame

failure_df = pd.DataFrame(results)


# Step 6: Save results

os.makedirs("outputs", exist_ok=True)

failure_df.to_csv(
    "outputs/failure_analysis.csv",
    index=False
)


# Step 7: Display results

print("\nFAILURE ANALYSIS RESULTS")

print("--------------------------")

print(failure_df.to_string(index=False))

print("\nTotal Fields:", len(failure_df))

print(
    "Correct Fields:",
    (failure_df["Recognition_Status"] == "CORRECT").sum()
)

print(
    "Incorrect Fields:",
    (failure_df["Recognition_Status"] == "INCORRECT").sum()
)

print("\nFailure analysis completed!")

print("Saved: outputs/failure_analysis.csv")