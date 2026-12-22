import streamlit as st
import pandas as pd
import subprocess
import sys
import os
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="Handwritten Form Digitization",
    page_icon="📝",
    layout="wide"
)

# Application title
st.title("Handwritten Form Digitization System")

st.write(
    "Upload a handwritten student form "
    "and automatically extract its information."
)

st.divider()

# Step 1: Upload form
st.header("1. Upload Student Form")

uploaded_file = st.file_uploader(
    "Choose a form image",
    type=["png", "jpg", "jpeg"]
)

# Step 2: Save uploaded image
if uploaded_file is not None:

    st.image(
        uploaded_file,
        caption="Uploaded Student Form",
        width=600
    )

    if st.button("Process Form"):

        os.makedirs("dataset/raw_forms", exist_ok=True)

        file_path = "dataset/raw_forms/form_001.png"

        with open(file_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        # Processing pipeline
        commands = [
            [
                [sys.executable, "preprocessing/image_preprocessing.py", "--no-show"],
                "Image Preprocessing"
            ],
            [
                [sys.executable, "segmentation/field_extraction.py", "--no-show"],
                "Field Extraction"
            ],
            [
                [sys.executable, "ocr/text_recognition.py"],
                "OCR Recognition"
            ],
            [
                [sys.executable, "cnn_model/predict_digit.py"],
                "CNN Digit Recognition"
            ],
            [
                [sys.executable, "validation/field_validation.py"],
                "Field Validation"
            ]
        ]

        success = True

        for cmd, step_name in commands:

            st.write(f"Running: {step_name}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )

            if result.returncode != 0:

                st.error(f"{step_name} failed!")

                st.code(result.stderr)

                success = False

                break

            st.success(f"{step_name} completed!")

        if success:

            st.session_state["processed"] = True

            st.success(
                "Form processing completed successfully!"
            )

# Step 3: Display extracted results
if st.session_state.get("processed", False):

    st.divider()

    st.header("2. Extracted Information")

    result_file = "outputs/final_validated_results.csv"

    if os.path.exists(result_file):

        df = pd.read_csv(result_file)

        st.dataframe(
            df,
            use_container_width=True
        )

        # Step 4: Human verification
        st.divider()

        st.header("3. Human Verification")

        st.info(
            "Review low-confidence fields and correct "
            "incorrectly recognized information."
        )

        edited_df = st.data_editor(
            df,
            disabled=["Field", "Confidence"],
            use_container_width=True,
            key="verification_table"
        )

        # Step 5: Save corrected results
        if st.button("Save Verified Results"):

            for index, row in edited_df.iterrows():

                field = row["Field"]
                value = str(row["Extracted_Value"]).strip()

                if value:

                    if field == "marks":

                        if value.isdigit() and 0 <= int(value) <= 100:

                            edited_df.at[index, "Status"] = "VERIFIED"

                            edited_df.at[index, "Validation"] = (
                                "Manually verified"
                            )

                    else:

                        edited_df.at[index, "Status"] = "VERIFIED"

                        edited_df.at[index, "Validation"] = (
                            "Manually verified"
                        )

            st.session_state["final_data"] = edited_df

            st.success("Verified information saved!")

        # Step 6: Excel and CSV download
        if "final_data" in st.session_state:

            final_data = st.session_state["final_data"]

            excel_buffer = BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                final_data.to_excel(
                    writer,
                    index=False,
                    sheet_name="Student Data"
                )

            st.divider()

            st.header("4. Download Results")

            st.download_button(
                "Download Excel File",
                data=excel_buffer.getvalue(),
                file_name="verified_student_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            csv_data = final_data.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download CSV File",
                data=csv_data,
                file_name="verified_student_data.csv",
                mime="text/csv"
            )