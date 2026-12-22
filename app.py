import streamlit as st
import pandas as pd
import subprocess
import sys
import os
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="Handwritten Form Digitization System",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS + Bootstrap Icons + Google Font (Inter)
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">

<style>
    /* Base typography & background */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    .stApp {
        background: linear-gradient(180deg, #eef3fb 0%, #f4f7fb 32%, #f8fafc 100%);
    }

    /* Reduce excessive top padding */
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 1180px !important;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e2e8f0;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem !important;
    }

    .hfd-sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        margin-bottom: 1.25rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid #e2e8f0;
    }

    .hfd-sidebar-logo {
        width: 40px;
        height: 40px;
        border-radius: 10px;
        background: linear-gradient(135deg, #2563eb 0%, #4f46e5 100%);
        color: #ffffff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.25rem;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
        flex-shrink: 0;
    }

    .hfd-sidebar-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.2;
    }

    .hfd-sidebar-sub {
        font-size: 0.75rem;
        color: #64748b;
    }

    .hfd-sidebar-heading {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #64748b;
        margin: 1rem 0 0.6rem 0;
    }

    .hfd-pipe-item {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.5rem 0.65rem;
        margin-bottom: 0.4rem;
        border-radius: 10px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        font-size: 0.84rem;
        font-weight: 500;
        color: #1e293b;
    }

    .hfd-pipe-num {
        width: 22px;
        height: 22px;
        border-radius: 50%;
        background: #dbeafe;
        color: #1d4ed8;
        font-size: 0.72rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    .hfd-tip-box {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-left: 4px solid #2563eb;
        border-radius: 10px;
        padding: 0.8rem 0.9rem;
        font-size: 0.82rem;
        color: #1e3a8a;
        line-height: 1.45;
        margin-top: 0.75rem;
    }

    /* Hero Banner */
    .hfd-hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 52%, #2563eb 100%);
        border-radius: 18px;
        padding: 2rem 2.25rem;
        color: #ffffff;
        box-shadow: 0 14px 30px rgba(15, 23, 42, 0.14);
        margin-bottom: 1.25rem;
    }

    .hfd-hero::after {
        content: "";
        position: absolute;
        top: -60px;
        right: -60px;
        width: 240px;
        height: 240px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(96, 165, 250, 0.28) 0%, rgba(96, 165, 250, 0) 70%);
        pointer-events: none;
    }

    .hfd-hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.24);
        backdrop-filter: blur(6px);
        color: #e0f2fe;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        padding: 0.3rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.85rem;
    }

    .hfd-hero h1 {
        color: #ffffff !important;
        font-size: 2.05rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
        margin: 0 0 0.45rem 0 !important;
        line-height: 1.18 !important;
    }

    .hfd-hero p {
        color: #dbeafe;
        font-size: 1rem;
        margin: 0 0 1.15rem 0;
        max-width: 680px;
        line-height: 1.5;
    }

    .hfd-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }

    .hfd-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 8px;
        padding: 0.3rem 0.7rem;
        font-size: 0.8rem;
        font-weight: 500;
        color: #f8fafc;
    }

    /* Stepper */
    .hfd-stepper {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.75rem;
        margin-bottom: 1.5rem;
    }

    .hfd-step {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.75rem 0.9rem;
        display: flex;
        align-items: center;
        gap: 0.7rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        transition: all 0.2s ease;
    }

    .hfd-step.active {
        border-color: #2563eb;
        background: #eff6ff;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.12);
    }

    .hfd-step.done {
        border-color: #86efac;
        background: #f0fdf4;
    }

    .hfd-step-icon {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.82rem;
        font-weight: 700;
        background: #e2e8f0;
        color: #475569;
        flex-shrink: 0;
    }

    .hfd-step.active .hfd-step-icon {
        background: #2563eb;
        color: #ffffff;
    }

    .hfd-step.done .hfd-step-icon {
        background: #16a34a;
        color: #ffffff;
    }

    .hfd-step-label {
        font-size: 0.8rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.15;
    }

    .hfd-step-sub {
        font-size: 0.72rem;
        color: #64748b;
        margin-top: 0.1rem;
    }

    /* Section Card Headers */
    .hfd-section-header {
        display: flex;
        align-items: center;
        gap: 0.7rem;
        margin: 0.35rem 0 0.85rem 0;
    }

    .hfd-section-icon {
        width: 38px;
        height: 38px;
        border-radius: 10px;
        background: #dbeafe;
        color: #1d4ed8;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        flex-shrink: 0;
    }

    .hfd-section-icon.green {
        background: #dcfce7;
        color: #15803d;
    }

    .hfd-section-icon.amber {
        background: #fef3c7;
        color: #b45309;
    }

    .hfd-section-icon.indigo {
        background: #e0e7ff;
        color: #4338ca;
    }

    .hfd-section-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
        line-height: 1.2;
    }

    .hfd-section-desc {
        font-size: 0.84rem;
        color: #64748b;
        margin: 0.1rem 0 0 0;
    }

    /* Card wrapper via Streamlit bordered containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff;
        border: 1px solid #e2e8f0 !important;
        border-radius: 16px !important;
        padding: 1.15rem 1.25rem !important;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04) !important;
        margin-bottom: 1.1rem;
    }

    /* File uploader dropzone styling */
    section[data-testid="stFileUploaderDropzone"] {
        background: #f8fafc !important;
        border: 2px dashed #93c5fd !important;
        border-radius: 14px !important;
        padding: 1.4rem 1.5rem !important;
        transition: all 0.2s ease !important;
    }

    section[data-testid="stFileUploaderDropzone"]:hover {
        background: #eff6ff !important;
        border-color: #2563eb !important;
    }

    /* Primary & secondary buttons */
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.6rem 1.2rem !important;
        border: 1px solid transparent !important;
        transition: all 0.18s ease !important;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563eb 0%, #4f46e5 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.28) !important;
    }

    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 20px rgba(37, 99, 235, 0.36) !important;
    }

    div.stDownloadButton > button {
        width: 100%;
        background: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04) !important;
    }

    div.stDownloadButton > button:hover {
        border-color: #2563eb !important;
        color: #1d4ed8 !important;
        background: #eff6ff !important;
        transform: translateY(-1px);
    }

    /* KPI Cards */
    .hfd-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.9rem;
        margin-bottom: 1.1rem;
    }

    .hfd-kpi {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.95rem 1.05rem;
        position: relative;
        overflow: hidden;
    }

    .hfd-kpi::before {
        content: "";
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 4px;
        background: #2563eb;
    }

    .hfd-kpi.green::before { background: #16a34a; }
    .hfd-kpi.amber::before { background: #d97706; }
    .hfd-kpi.indigo::before { background: #4f46e5; }

    .hfd-kpi-label {
        font-size: 0.74rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748b;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }

    .hfd-kpi-val {
        font-size: 1.55rem;
        font-weight: 800;
        color: #0f172a;
        margin-top: 0.25rem;
        line-height: 1.1;
    }

    /* Bootstrap-style alert banner */
    .hfd-alert {
        display: flex;
        align-items: flex-start;
        gap: 0.7rem;
        padding: 0.85rem 1rem;
        border-radius: 10px;
        font-size: 0.87rem;
        line-height: 1.45;
        margin-bottom: 0.9rem;
    }

    .hfd-alert-info {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        color: #1e40af;
    }

    .hfd-alert-success {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: #166534;
    }

    /* Meta rows in upload panel */
    .hfd-meta-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.95rem 1rem;
        margin-bottom: 1rem;
    }

    .hfd-meta-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.4rem 0;
        border-bottom: 1px dashed #e2e8f0;
        font-size: 0.86rem;
    }

    .hfd-meta-row:last-child {
        border-bottom: none;
        padding-bottom: 0;
    }

    .hfd-meta-key { color: #64748b; font-weight: 500; }
    .hfd-meta-val { color: #0f172a; font-weight: 600; }

    /* Export cards */
    .hfd-export-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.65rem;
        display: flex;
        align-items: center;
        gap: 0.85rem;
    }

    .hfd-export-icon {
        width: 44px;
        height: 44px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.35rem;
        flex-shrink: 0;
    }

    .hfd-export-icon.excel { background: #dcfce7; color: #15803d; }
    .hfd-export-icon.csv { background: #dbeafe; color: #1d4ed8; }

    .hfd-export-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #0f172a;
    }

    .hfd-export-sub {
        font-size: 0.78rem;
        color: #64748b;
    }

    /* Footer */
    .hfd-footer {
        text-align: center;
        color: #64748b;
        font-size: 0.8rem;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #e2e8f0;
    }

    @media (max-width: 768px) {
        .hfd-stepper, .hfd-kpi-grid {
            grid-template-columns: repeat(2, 1fr);
        }
        .hfd-hero {
            padding: 1.4rem 1.3rem;
        }
        .hfd-hero h1 {
            font-size: 1.5rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("""
    <div class="hfd-sidebar-brand">
        <div class="hfd-sidebar-logo"><i class="bi bi-file-earmark-text"></i></div>
        <div>
            <div class="hfd-sidebar-title">Form Digitizer AI</div>
            <div class="hfd-sidebar-sub">OCR + CNN Pipeline</div>
        </div>
    </div>

    <div class="hfd-sidebar-heading">Processing Pipeline</div>
    <div class="hfd-pipe-item"><div class="hfd-pipe-num">1</div><span>Image Preprocessing</span></div>
    <div class="hfd-pipe-item"><div class="hfd-pipe-num">2</div><span>Field Segmentation</span></div>
    <div class="hfd-pipe-item"><div class="hfd-pipe-num">3</div><span>EasyOCR Text Extraction</span></div>
    <div class="hfd-pipe-item"><div class="hfd-pipe-num">4</div><span>CNN Digit Recognition</span></div>
    <div class="hfd-pipe-item"><div class="hfd-pipe-num">5</div><span>Confidence Validation</span></div>

    <div class="hfd-sidebar-heading">Extracted Fields</div>
    <div style="display:flex;flex-wrap:wrap;gap:0.4rem;">
        <span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#334155;font-size:0.75rem;font-weight:600;padding:0.2rem 0.55rem;border-radius:999px;">Student Name</span>
        <span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#334155;font-size:0.75rem;font-weight:600;padding:0.2rem 0.55rem;border-radius:999px;">Roll Number</span>
        <span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#334155;font-size:0.75rem;font-weight:600;padding:0.2rem 0.55rem;border-radius:999px;">Marks (0–100)</span>
        <span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#334155;font-size:0.75rem;font-weight:600;padding:0.2rem 0.55rem;border-radius:999px;">Date</span>
    </div>

    <div class="hfd-tip-box">
        <strong><i class="bi bi-lightbulb"></i> Best Scan Tips</strong><br>
        Use a flat, well-lit image with clear handwriting inside each box for highest OCR and CNN confidence (<strong>&ge; 60%</strong> auto-approved).
    </div>
    """, unsafe_allow_html=True)

# Hero Header
st.markdown("""
<div class="hfd-hero">
    <div class="hfd-hero-badge"><i class="bi bi-stars"></i> AI &bull; OpenCV &bull; EasyOCR &bull; PyTorch CNN</div>
    <h1>Handwritten Form Digitization System</h1>
    <p>Upload a scanned handwritten student form to automatically preprocess, extract fields, recognize digits with a custom CNN, validate confidence, and export clean Excel/CSV reports.</p>
    <div class="hfd-chips">
        <span class="hfd-chip"><i class="bi bi-cpu"></i> Deep Learning Digit Recognition</span>
        <span class="hfd-chip"><i class="bi bi-shield-check"></i> Confidence-Based Verification</span>
        <span class="hfd-chip"><i class="bi bi-file-earmark-spreadsheet"></i> One-Click Excel &amp; CSV Export</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Helper to render stepper
def render_stepper(has_upload: bool, is_processed: bool, is_saved: bool):
    s1 = "done" if is_processed else "active"
    s2 = "done" if is_processed else ("active" if has_upload else "")
    s3 = "done" if is_saved else ("active" if is_processed else "")
    s4 = "done" if is_saved else ""

    def icon(cls, num):
        return '<i class="bi bi-check-lg"></i>' if cls == "done" else str(num)

    st.markdown(f"""
    <div class="hfd-stepper">
        <div class="hfd-step {s1}">
            <div class="hfd-step-icon">{icon(s1, 1)}</div>
            <div>
                <div class="hfd-step-label">Upload Form</div>
                <div class="hfd-step-sub">PNG / JPG / JPEG</div>
            </div>
        </div>
        <div class="hfd-step {s2}">
            <div class="hfd-step-icon">{icon(s2, 2)}</div>
            <div>
                <div class="hfd-step-label">AI Extraction</div>
                <div class="hfd-step-sub">OCR + CNN Pipeline</div>
            </div>
        </div>
        <div class="hfd-step {s3}">
            <div class="hfd-step-icon">{icon(s3, 3)}</div>
            <div>
                <div class="hfd-step-label">Verify Fields</div>
                <div class="hfd-step-sub">Human-in-the-loop</div>
            </div>
        </div>
        <div class="hfd-step {s4}">
            <div class="hfd-step-icon">{icon(s4, 4)}</div>
            <div>
                <div class="hfd-step-label">Export Data</div>
                <div class="hfd-step-sub">Excel &amp; CSV Files</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Placeholder for stepper (updated dynamically)
stepper_placeholder = st.empty()

# Step 1: Upload Form Card
with st.container(border=True):
    st.markdown("""
    <div class="hfd-section-header">
        <div class="hfd-section-icon"><i class="bi bi-cloud-arrow-up-fill"></i></div>
        <div>
            <div class="hfd-section-title">1. Upload Student Form</div>
            <div class="hfd-section-desc">Drag and drop a handwritten form image below to begin digitization.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Choose a form image",
        type=["png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )

    if uploaded_file is not None:
        file_size_kb = uploaded_file.size / 1024
        file_ext = os.path.splitext(uploaded_file.name)[1].upper().replace(".", "")

        col_img, col_act = st.columns([1.35, 1], gap="large")

        with col_img:
            st.image(
                uploaded_file,
                caption=f"Preview: {uploaded_file.name}",
                use_container_width=True
            )

        with col_act:
            st.markdown(f"""
            <div class="hfd-meta-box">
                <div style="font-weight:700;color:#0f172a;font-size:0.9rem;margin-bottom:0.5rem;">
                    <i class="bi bi-file-earmark-image text-primary"></i> File Details
                </div>
                <div class="hfd-meta-row">
                    <span class="hfd-meta-key">Filename</span>
                    <span class="hfd-meta-val">{uploaded_file.name}</span>
                </div>
                <div class="hfd-meta-row">
                    <span class="hfd-meta-key">Format</span>
                    <span class="hfd-meta-val">{file_ext}</span>
                </div>
                <div class="hfd-meta-row">
                    <span class="hfd-meta-key">File Size</span>
                    <span class="hfd-meta-val">{file_size_kb:.1f} KB</span>
                </div>
                <div class="hfd-meta-row">
                    <span class="hfd-meta-key">Pipeline</span>
                    <span class="hfd-meta-val">5 Automated Stages</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            process_clicked = st.button(
                "Process & Extract Form",
                type="primary",
                use_container_width=True
            )

            if process_clicked:
                os.makedirs("dataset/raw_forms", exist_ok=True)
                file_path = "dataset/raw_forms/form_001.png"

                with open(file_path, "wb") as file:
                    file.write(uploaded_file.getbuffer())

                commands = [
                    ([sys.executable, "preprocessing/image_preprocessing.py", "--no-show"], "Image Preprocessing"),
                    ([sys.executable, "segmentation/field_extraction.py", "--no-show"], "Field Extraction"),
                    ([sys.executable, "ocr/text_recognition.py"], "OCR Recognition"),
                    ([sys.executable, "cnn_model/predict_digit.py"], "CNN Digit Recognition"),
                    ([sys.executable, "validation/field_validation.py"], "Field Validation")
                ]

                progress_bar = st.progress(0, text="Starting pipeline...")
                status_box = st.status("Running AI extraction pipeline...", expanded=True)
                success = True

                for idx, (cmd, step_name) in enumerate(commands, start=1):
                    progress_bar.progress((idx - 1) / len(commands), text=f"Step {idx}/5: {step_name}...")
                    status_box.write(f"Running **{step_name}**...")

                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        text=True
                    )

                    if result.returncode != 0:
                        status_box.update(label=f"{step_name} failed", state="error", expanded=True)
                        st.error(f"{step_name} failed!")
                        st.code(result.stderr)
                        success = False
                        break

                    status_box.write(f"✅ **{step_name}** completed")
                    progress_bar.progress(idx / len(commands), text=f"Completed {step_name}")

                if success:
                    status_box.update(label="All 5 pipeline stages completed successfully!", state="complete", expanded=False)
                    progress_bar.empty()
                    st.session_state["processed"] = True
                    st.session_state.pop("final_data", None)
                    st.success("Form processing completed! Review the extracted information below.")

# Step 2, 3, 4 when processed
if st.session_state.get("processed", False):
    result_file = "outputs/final_validated_results.csv"

    if os.path.exists(result_file):
        df = pd.read_csv(result_file)

        # Compute summary KPIs
        total_fields = len(df)
        approved_count = int((df["Status"].astype(str).str.upper() == "APPROVED").sum()) if "Status" in df.columns else 0
        review_count = int((df["Status"].astype(str).str.upper() == "REVIEW").sum()) if "Status" in df.columns else 0
        avg_conf = float(df["Confidence"].mean() * 100) if "Confidence" in df.columns and total_fields > 0 else 0.0

        # Step 2: Extracted Information
        with st.container(border=True):
            st.markdown("""
            <div class="hfd-section-header">
                <div class="hfd-section-icon indigo"><i class="bi bi-table"></i></div>
                <div>
                    <div class="hfd-section-title">2. Extracted Information</div>
                    <div class="hfd-section-desc">Summary metrics and raw OCR/CNN predictions before manual review.</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="hfd-kpi-grid">
                <div class="hfd-kpi">
                    <div class="hfd-kpi-label"><span>Total Fields</span><i class="bi bi-list-check"></i></div>
                    <div class="hfd-kpi-val">{total_fields}</div>
                </div>
                <div class="hfd-kpi green">
                    <div class="hfd-kpi-label"><span>Approved</span><i class="bi bi-check-circle"></i></div>
                    <div class="hfd-kpi-val">{approved_count}</div>
                </div>
                <div class="hfd-kpi amber">
                    <div class="hfd-kpi-label"><span>Needs Review</span><i class="bi bi-exclamation-triangle"></i></div>
                    <div class="hfd-kpi-val">{review_count}</div>
                </div>
                <div class="hfd-kpi indigo">
                    <div class="hfd-kpi-label"><span>Avg Confidence</span><i class="bi bi-speedometer2"></i></div>
                    <div class="hfd-kpi-val">{avg_conf:.1f}%</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Field": st.column_config.TextColumn("Field"),
                    "Extracted_Value": st.column_config.TextColumn("Extracted Value"),
                    "Confidence": st.column_config.ProgressColumn(
                        "Confidence",
                        format="%.2f",
                        min_value=0.0,
                        max_value=1.0
                    ),
                    "Validation": st.column_config.TextColumn("Validation Note"),
                    "Status": st.column_config.TextColumn("Status")
                }
            )

        # Step 3: Human Verification
        with st.container(border=True):
            st.markdown("""
            <div class="hfd-section-header">
                <div class="hfd-section-icon amber"><i class="bi bi-pencil-square"></i></div>
                <div>
                    <div class="hfd-section-title">3. Human Verification</div>
                    <div class="hfd-section-desc">Double-click any cell in <strong>Extracted Value</strong> to fix low-confidence or misread text.</div>
                </div>
            </div>

            <div class="hfd-alert hfd-alert-info">
                <i class="bi bi-info-circle-fill" style="margin-top:2px;"></i>
                <div>Fields marked <strong>REVIEW</strong> have low confidence or failed format validation. Update the value below and click <strong>Save Verified Results</strong> to approve and unlock exports.</div>
            </div>
            """, unsafe_allow_html=True)

            edited_df = st.data_editor(
                df,
                disabled=["Field", "Confidence"],
                use_container_width=True,
                hide_index=True,
                key="verification_table",
                column_config={
                    "Field": st.column_config.TextColumn("Field"),
                    "Extracted_Value": st.column_config.TextColumn("Extracted Value"),
                    "Confidence": st.column_config.ProgressColumn(
                        "Confidence",
                        format="%.2f",
                        min_value=0.0,
                        max_value=1.0
                    ),
                    "Validation": st.column_config.TextColumn("Validation Note"),
                    "Status": st.column_config.TextColumn("Status")
                }
            )

            col_save_btn, col_save_note = st.columns([1, 2])
            with col_save_btn:
                save_clicked = st.button(
                    "Save Verified Results",
                    type="primary",
                    use_container_width=True
                )

            if save_clicked:
                invalid_marks = False
                for index, row in edited_df.iterrows():
                    field = row["Field"]
                    value = str(row["Extracted_Value"]).strip()

                    if value:
                        if field == "marks":
                            if value.isdigit() and 0 <= int(value) <= 100:
                                edited_df.at[index, "Status"] = "VERIFIED"
                                edited_df.at[index, "Validation"] = "Manually verified"
                            else:
                                invalid_marks = True
                        else:
                            edited_df.at[index, "Status"] = "VERIFIED"
                            edited_df.at[index, "Validation"] = "Manually verified"

                st.session_state["final_data"] = edited_df

                if invalid_marks:
                    st.warning("Saved, but 'marks' must be a number between 0 and 100 to be marked VERIFIED.")
                else:
                    st.markdown("""
                    <div class="hfd-alert hfd-alert-success" style="margin-top:0.75rem;margin-bottom:0;">
                        <i class="bi bi-check-circle-fill" style="margin-top:2px;"></i>
                        <div><strong>Verified information saved!</strong> Your Excel and CSV files are ready for download below.</div>
                    </div>
                    """, unsafe_allow_html=True)

        # Step 4: Download Results
        if "final_data" in st.session_state:
            final_data = st.session_state["final_data"]

            excel_buffer = BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                final_data.to_excel(
                    writer,
                    index=False,
                    sheet_name="Student Data"
                )

            csv_data = final_data.to_csv(index=False).encode("utf-8")

            with st.container(border=True):
                st.markdown("""
                <div class="hfd-section-header">
                    <div class="hfd-section-icon green"><i class="bi bi-download"></i></div>
                    <div>
                        <div class="hfd-section-title">4. Download Results</div>
                        <div class="hfd-section-desc">Export the verified student form data in your preferred format.</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                dl_col1, dl_col2 = st.columns(2, gap="medium")

                with dl_col1:
                    st.markdown("""
                    <div class="hfd-export-card">
                        <div class="hfd-export-icon excel"><i class="bi bi-file-earmark-excel-fill"></i></div>
                        <div>
                            <div class="hfd-export-title">Microsoft Excel (.xlsx)</div>
                            <div class="hfd-export-sub">Formatted sheet named &ldquo;Student Data&rdquo;</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.download_button(
                        "Download Excel File",
                        data=excel_buffer.getvalue(),
                        file_name="verified_student_data.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )

                with dl_col2:
                    st.markdown("""
                    <div class="hfd-export-card">
                        <div class="hfd-export-icon csv"><i class="bi bi-filetype-csv"></i></div>
                        <div>
                            <div class="hfd-export-title">Comma-Separated Values (.csv)</div>
                            <div class="hfd-export-sub">UTF-8 plain text ready for databases &amp; scripts</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.download_button(
                        "Download CSV File",
                        data=csv_data,
                        file_name="verified_student_data.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

# Update top stepper with final state
with stepper_placeholder.container():
    render_stepper(
        has_upload=uploaded_file is not None,
        is_processed=st.session_state.get("processed", False),
        is_saved="final_data" in st.session_state
    )

# Footer
st.markdown("""
<div class="hfd-footer">
    Handwritten Form Digitization System &bull; Built with <strong>Streamlit</strong>, <strong>OpenCV</strong>, <strong>EasyOCR</strong> &amp; <strong>PyTorch CNN</strong>
</div>
""", unsafe_allow_html=True)
