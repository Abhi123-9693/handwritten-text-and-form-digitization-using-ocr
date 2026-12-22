import pandas as pd
import matplotlib.pyplot as plt
import os

# Create output folder
os.makedirs("outputs/dashboard", exist_ok=True)


# --------------------------------
# 1. FIELD ACCURACY GRAPH
# --------------------------------

accuracy = pd.read_csv(
    "outputs/accuracy_results.csv"
)

plt.figure(figsize=(10, 5))

plt.bar(
    accuracy["Field"],
    accuracy["Accuracy_Percentage"]
)

plt.title("Field Level Recognition Accuracy")

plt.xlabel("Fields")

plt.ylabel("Accuracy (%)")

plt.ylim(0, 110)

plt.tight_layout()

plt.savefig(
    "outputs/dashboard/accuracy_graph.png"
)

plt.close()


# --------------------------------
# 2. HUMAN VERIFICATION GRAPH
# --------------------------------

human = pd.read_csv(
    "outputs/human_verification_analysis.csv"
)

review = human.loc[
    human["Metric"] == "Human Verification Rate",
    "Value"
].iloc[0]

approved = human.loc[
    human["Metric"] == "Automatic Approval Rate",
    "Value"
].iloc[0]

plt.figure(figsize=(7, 5))

plt.bar(
    ["Human Review", "Automatic Approval"],
    [review, approved]
)

plt.title("Human Verification Analysis")

plt.ylabel("Percentage (%)")

plt.ylim(0, 110)

plt.tight_layout()

plt.savefig(
    "outputs/dashboard/human_verification_graph.png"
)

plt.close()


# --------------------------------
# 3. PREPROCESSING GRAPH
# --------------------------------

preprocessing = pd.read_csv(
    "outputs/preprocessing_comparison.csv"
)

plt.figure(figsize=(10, 5))

plt.bar(
    preprocessing["Technique"],
    preprocessing["Mean_Brightness"]
)

plt.title("Preprocessing Technique Comparison")

plt.xlabel("Techniques")

plt.ylabel("Mean Brightness")

plt.xticks(rotation=20)

plt.tight_layout()

plt.savefig(
    "outputs/dashboard/preprocessing_graph.png"
)

plt.close()


# --------------------------------
# FINAL MESSAGE
# --------------------------------

print("\nPERFORMANCE DASHBOARD CREATED")

print("1. Accuracy Graph Created")

print("2. Human Verification Graph Created")

print("3. Preprocessing Graph Created")

print("\nAll graphs saved successfully!")

print("Location: outputs/dashboard/")