
import streamlit as st
from pathlib import Path
from datetime import datetime
import base64

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="E-Challan | Smart Traffic System",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS = BASE_DIR / "ui" / "assets"
OUTPUTS = BASE_DIR / "outputs"
EVIDENCE_DIR = OUTPUTS / "uploads"

UNI_LOGO = ASSETS / "narowal_logo.jpeg"
ECHALLAN_LOGO = ASSETS / "echallan_logo.png"

EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# SESSION STATE
# ==========================================

if "history" not in st.session_state:
    st.session_state.history = []

# ==========================================
# WATERMARK IMAGE
# ==========================================

def get_image_base64(path):
    if path.exists():
        return base64.b64encode(path.read_bytes()).decode()
    return None

challan_img = get_image_base64(ECHALLAN_LOGO)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #f5faf6;
    color: #20392a;
}

.stMainBlockContainer {
    max-width: 1350px;
    padding-top: 2rem;
}

/* Background watermark */

.stApp::before {
    content: "";
    position: fixed;
    width: 480px;
    height: 480px;
    top: 52%;
    left: 60%;
    transform: translate(-50%, -50%);
    background-repeat: no-repeat;
    background-position: center;
    background-size: contain;
    opacity: 0.08;
    pointer-events: none;
    z-index: 0;
}

/* Main content */

.stMainBlockContainer {
    position: relative;
    z-index: 1;
}

h1, h2, h3, h4 {
    color: #145c35 !important;
}

p, li, label {
    color: #263d2e;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #e8f3eb;
    border-right: 1px solid #c6dccb;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #17472c !important;
}

/* Select boxes */

div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #173d28 !important;
}

/* File uploader */

[data-testid="stFileUploader"] {
    background-color: #ffffff;
    border: 2px dashed #27834b;
    border-radius: 12px;
    padding: 15px;
}

/* Buttons */

.stButton > button,
.stDownloadButton > button {
    background-color: #147a43 !important;
    color: #ffffff !important;
    border: 1px solid #106637 !important;
    border-radius: 9px;
    min-height: 44px;
    font-weight: 700;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #0d5d32 !important;
    color: #ffffff !important;
}

/* Metrics */

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #17472c !important;
}

/* Detection cards */

.result-card {
    background-color: #ffffff;
    border: 1px solid #cbded0;
    border-left: 6px solid #27834b;
    border-radius: 12px;
    padding: 20px;
    min-height: 155px;
    box-shadow: 0 3px 10px rgba(20, 70, 40, 0.07);
}

.result-card h4 {
    color: #145c35 !important;
    font-size: 21px;
    margin-top: 0;
    margin-bottom: 15px;
}

.result-status {
    color: #145c35 !important;
    font-size: 17px;
    font-weight: bold;
    margin-bottom: 10px;
}

.result-note {
    color: #354d3d !important;
    font-size: 14px;
    line-height: 1.6;
}

/* Alerts */

[data-testid="stAlert"] {
    border-radius: 10px;
}

[data-testid="stAlert"] p {
    color: #263d2e !important;
}

/* Footer */

.footer {
    text-align: center;
    color: #354d3d;
    padding: 25px;
    border-top: 1px solid #cbded0;
    margin-top: 30px;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# APPLY WATERMARK
# ==========================================

if challan_img:
    st.markdown(f"""
<style>
.stApp::before {{
    background-image: url("data:image/png;base64,{challan_img}");
}}
</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================

col1, col2, col3 = st.columns([1, 4, 1])

with col1:
    if UNI_LOGO.exists():
        st.image(str(UNI_LOGO), width=100)
    else:
        st.write("University of Narowal")

with col2:
    st.markdown(
        "<h1 style='text-align:center;'>E-CHALLAN</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "SMART TRAFFIC MANAGEMENT SYSTEM"
        "</p>",
        unsafe_allow_html=True
    )

with col3:
    if ECHALLAN_LOGO.exists():
        st.image(str(ECHALLAN_LOGO), width=100)

st.divider()

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚙️ Detection Settings")
st.sidebar.divider()

detection_type = st.sidebar.selectbox(
    "Select Detection Module",
    ["Helmet Detection", "Phone Detection", "Both"]
)

confidence = st.sidebar.slider(
    "Confidence Threshold",
    min_value=0.10,
    max_value=1.00,
    value=0.25,
    step=0.05
)

st.sidebar.divider()

media_type = st.sidebar.radio(
    "Input Type",
    ["Image", "Video"]
)

st.sidebar.divider()

st.sidebar.success("UI System Ready")

st.sidebar.caption(
    "Detection models will be connected after "
    "the team modules are ready."
)

# ==========================================
# MAIN TITLE
# ==========================================

st.markdown(
    "<h2 style='text-align:center;'>"
    "Smart Traffic Violation Detection"
    "</h2>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;'>"
    "AI-Powered Helmet Compliance & Mobile Phone Detection"
    "</p>",
    unsafe_allow_html=True
)

st.write("")

# ==========================================
# DASHBOARD METRICS
# ==========================================

m1, m2, m3 = st.columns(3)

with m1:
    st.metric("Detection Modules", "2")

with m2:
    st.metric("Evidence Saved", len(st.session_state.history))

with m3:
    st.metric("System Status", "Ready")

st.divider()

# ==========================================
# TABS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "📷 Detection Workspace",
    "📁 Evidence History",
    "ℹ️ About Project"
])

# ==========================================
# TAB 1: DETECTION WORKSPACE
# ==========================================

with tab1:

    st.subheader("Upload Traffic Media")

    st.write(
        "Upload a traffic image or video for analysis."
    )

    if media_type == "Image":
        uploaded_file = st.file_uploader(
            "Choose Traffic Image",
            type=["jpg", "jpeg", "png"],
            key="image_upload"
        )
    else:
        uploaded_file = st.file_uploader(
            "Choose Traffic Video",
            type=["mp4", "mov", "avi"],
            key="video_upload"
        )

    if uploaded_file:

        st.success("Media uploaded successfully!")

        file_bytes = uploaded_file.getvalue()

        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown("### Media Preview")

            if media_type == "Image":
                st.image(
                    file_bytes,
                    use_container_width=True
                )
            else:
                st.video(file_bytes)

        with col2:
            st.markdown("### Selected Settings")

            st.write("**Detection:**", detection_type)
            st.write("**Confidence:**", f"{confidence * 100:.0f}%")
            st.write("**Input Type:**", media_type)
            st.write("**File Name:**", uploaded_file.name)

            st.download_button(
                "⬇️ Download Original Media",
                data=file_bytes,
                file_name=uploaded_file.name,
                mime=uploaded_file.type or "application/octet-stream",
                use_container_width=True
            )

        st.divider()

        # ==================================
        # SAVE EVIDENCE
        # ==================================

        st.markdown("### Evidence Management")

        if st.button(
            "💾 Save Uploaded Evidence",
            use_container_width=True
        ):

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            safe_name = Path(uploaded_file.name).name
            save_name = f"{timestamp}_{safe_name}"
            save_path = EVIDENCE_DIR / save_name

            save_path.write_bytes(file_bytes)

            st.session_state.history.append({
                "File": save_name,
                "Type": media_type,
                "Detection": detection_type,
                "Confidence": f"{confidence:.2f}",
                "Saved At": datetime.now().strftime(
                    "%d-%m-%Y %H:%M:%S"
                ),
                "Path": str(save_path)
            })

            st.success("Evidence saved successfully!")

        st.divider()

        # ==================================
        # AI DETECTION RESULTS
        # ==================================

        st.markdown("### AI Detection Results")

        st.caption(
            "Separate result panels for Helmet and Phone Detection."
        )

        helmet_status = (
            "Waiting for model integration"
            if detection_type in ["Helmet Detection", "Both"]
            else "Not selected"
        )

        phone_status = (
            "Waiting for model integration"
            if detection_type in ["Phone Detection", "Both"]
            else "Not selected"
        )

        result_col1, result_col2 = st.columns(2)

        with result_col1:
            st.markdown(
                f"""<div class="result-card">
<h4>🪖 Helmet Detection</h4>
<div class="result-status">{helmet_status}</div>
<div class="result-note">
Checks whether the rider is wearing a helmet.
Actual detection will appear after model integration.
</div>
</div>""",
                unsafe_allow_html=True
            )

        with result_col2:
            st.markdown(
                f"""<div class="result-card">
<h4>📱 Mobile Phone Detection</h4>
<div class="result-status">{phone_status}</div>
<div class="result-note">
Checks whether the rider is using a mobile phone.
Actual detection will appear after model integration.
</div>
</div>""",
                unsafe_allow_html=True
            )

        st.warning(
            "No AI detection has been performed yet. "
            "These panels show module status only. "
            "Actual violation results will appear after "
            "the authorized detection functions are integrated."
        )

    else:
        st.info(
            "Please select and upload a traffic image or video."
        )

# ==========================================
# TAB 2: EVIDENCE HISTORY
# ==========================================

with tab2:

    st.subheader("Saved Evidence History")

    if st.session_state.history:

        history_data = [
            {
                key: value
                for key, value in item.items()
                if key != "Path"
            }
            for item in st.session_state.history
        ]

        st.dataframe(
            history_data,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Download Saved Evidence")

        for index, item in enumerate(
            reversed(st.session_state.history)
        ):

            evidence_path = Path(item["Path"])

            if evidence_path.exists():

                evidence_bytes = evidence_path.read_bytes()

                st.download_button(
                    label=f"⬇️ {item['File']}",
                    data=evidence_bytes,
                    file_name=item["File"],
                    key=f"download_{index}"
                )

    else:
        st.info(
            "No evidence saved yet. Upload media "
            "and click Save Uploaded Evidence."
        )

# ==========================================
# TAB 3: ABOUT PROJECT
# ==========================================

with tab3:

    st.subheader("About E-Challan")

    st.write(
        "E-Challan is an automated traffic violation "
        "detection project developed to review helmet "
        "compliance and mobile phone use."
    )

    st.markdown("### Project Modules")

    st.markdown("""
- **Helmet Detection:** Identifies helmet non-compliance.
- **Phone Detection:** Identifies mobile phone use.
- **Unified Interface:** Provides media upload and result review.
- **Evidence Management:** Saves uploaded evidence for review.
""")

    st.markdown("### Development Team")

    st.write("**Ayesha Tanveer:** User Interface")
    st.write("**Muhammad Farhan Khalid:** Helmet Detection")
    st.write("**Laiyba Tariq:** Phone Detection")

    st.markdown("### Technologies")

    st.write(
        "Python | Streamlit | Computer Vision | YOLO"
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div class="footer">
<b>E-Challan Smart Traffic Management System</b>
<br>
University of Narowal | Department of Computer Science
<br>
<small>Academic Project</small>
</div>
""", unsafe_allow_html=True)
