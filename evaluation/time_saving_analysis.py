import pandas as pd
import os
import time

# Step 1: Number of forms
number_of_forms = 20

# Step 2: Manual typing time per form (seconds)
manual_time_per_form = 120

# Step 3: Measure automated processing time
start_time = time.time()

# Load OCR results
ocr_data = pd.read_csv(
    "outputs/final_validated_results.csv"
)

end_time = time.time()

automated_time_per_form = end_time - start_time

# Step 4: Calculate total time

manual_total_time = (
    number_of_forms * manual_time_per_form
)

automated_total_time = (
    number_of_forms * automated_time_per_form
)

# Step 5: Calculate saved time

time_saved = (
    manual_total_time - automated_total_time
)

if manual_total_time > 0:

    saving_percentage = (
        time_saved / manual_total_time
    ) * 100

else:

    saving_percentage = 0

# Step 6: Display results

print("\nTIME SAVING ANALYSIS")
print("-------------------------")

print("Total Forms:", number_of_forms)

print(
    "Manual Time:",
    manual_total_time,
    "seconds"
)

print(
    "Automated Time:",
    round(automated_total_time, 2),
    "seconds"
)

print(
    "Time Saved:",
    round(time_saved, 2),
    "seconds"
)

print(
    "Time Saving Percentage:",
    round(saving_percentage, 2),
    "%"
)

# Step 7: Save results

results = pd.DataFrame({

    "Metric": [
        "Total Forms",
        "Manual Time (seconds)",
        "Automated Time (seconds)",
        "Time Saved (seconds)",
        "Time Saving Percentage"
    ],

    "Value": [
        number_of_forms,
        manual_total_time,
        round(automated_total_time, 2),
        round(time_saved, 2),
        round(saving_percentage, 2)
    ]

})

os.makedirs("outputs", exist_ok=True)

results.to_csv(
    "outputs/time_saving_analysis.csv",
    index=False
)

print("\nTime saving analysis completed!")

print("Saved: outputs/time_saving_analysis.csv")