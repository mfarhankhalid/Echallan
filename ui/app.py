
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
# HELPER FUNCTIONS
# ==========================================

def get_image_base64(path):
    if path.exists():
        return base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")
    return None


def save_evidence(uploaded_file, detection, confidence, media_type):

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    safe_name = Path(uploaded_file.name).name
    save_name = f"{timestamp}_{safe_name}"

    save_path = EVIDENCE_DIR / save_name

    save_path.write_bytes(uploaded_file.getvalue())

    record = {
        "File": save_name,
        "Type": media_type,
        "Detection": detection,
        "Confidence": f"{confidence:.2f}",
        "Saved At": datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        ),
        "Path": str(save_path)
    }

    st.session_state.history.append(record)

    return save_name


challan_img = get_image_base64(ECHALLAN_LOGO)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #f5faf6;
    color: #20392a;
}

.stMainBlockContainer {
    max-width: 1400px;
    padding-top: 1.5rem;
}

/* Watermark */

.stApp::before {
    content: "";
    position: fixed;
    width: 470px;
    height: 470px;
    top: 53%;
    left: 60%;
    transform: translate(-50%, -50%);
    background-repeat: no-repeat;
    background-position: center;
    background-size: contain;
    opacity: 0.08;
    pointer-events: none;
    z-index: 0;
}

/* Content layering */

.stMainBlockContainer {
    position: relative;
    z-index: 1;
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

/* Headings */

h1, h2, h3, h4 {
    color: #145c35 !important;
}

/* Text */

p, li, label {
    color: #263d2e;
}

/* Input fields */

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

[data-testid="stFileUploader"] * {
    color: #203c2b !important;
}

/* Buttons */

.stButton > button,
.stDownloadButton > button {
    background-color: #147a43 !important;
    color: #ffffff !important;
    border: 1px solid #106637 !important;
    border-radius: 9px;
    min-height: 42px;
    font-weight: 700;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #0d5d32 !important;
    color: #ffffff !important;
}

/* Metrics */

[data-testid="stMetric"] {
    background-color: #ffffff;
    border: 1px solid #cbded0;
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 2px 8px rgba(20, 70, 40, 0.05);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #17472c !important;
}

/* Dashboard cards */

.dashboard-card {
    background-color: #ffffff;
    border: 1px solid #cbded0;
    border-left: 5px solid #27834b;
    border-radius: 12px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 3px 10px rgba(20, 70, 40, 0.06);
}

.dashboard-card h4 {
    color: #145c35 !important;
    margin: 0 0 12px 0;
    font-size: 17px;
}

.dashboard-number {
    font-size: 25px;
    font-weight: bold;
    color: #147a43;
}

.dashboard-description {
    font-size: 13px;
    color: #52685a;
}

/* Detection cards */

.result-card {
    background-color: #ffffff;
    border: 1px solid #cbded0;
    border-left: 6px solid #27834b;
    border-radius: 12px;
    padding: 20px;
    min-height: 155px;
    box-shadow: 0 3px 10px rgba(20, 70, 40, 0.06);
}

.result-card h4 {
    color: #145c35 !important;
    font-size: 20px;
    margin-top: 0;
    margin-bottom: 15px;
}

.result-status {
    color: #145c35 !important;
    font-size: 16px;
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
        background-image:
        url("data:image/png;base64,{challan_img}");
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
        st.caption("University Logo")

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
    else:
        st.caption("E-Challan Logo")

st.divider()

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown(
    "<h2 style='text-align:center;'>E-CHALLAN</h2>",
    unsafe_allow_html=True
)

st.sidebar.caption("Traffic Management System")

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Detection Workspace",
        "Evidence History",
        "About Project"
    ],
    index=0
)

st.sidebar.divider()

# ==========================================
# DETECTION SETTINGS
# ==========================================

st.sidebar.subheader("Detection Settings")

detection_type = st.sidebar.selectbox(
    "Select Detection Module",
    [
        "Helmet Detection",
        "Phone Detection",
        "Both"
    ]
)

confidence = st.sidebar.slider(
    "Confidence Threshold",
    min_value=0.10,
    max_value=1.00,
    value=0.25,
    step=0.05
)

media_type = st.sidebar.radio(
    "Input Type",
    ["Image", "Video"]
)

st.sidebar.divider()

st.sidebar.success("UI System Ready")

st.sidebar.caption(
    "AI models are awaiting integration."
)

# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("Dashboard")

    st.caption(
        "E-Challan Smart Traffic Management Overview"
    )

    total_evidence = len(st.session_state.history)

    st.markdown("### Traffic Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.markdown(f"""
        <div class="dashboard-card">
            <h4>Total Evidence</h4>
            <div class="dashboard-number">{total_evidence}</div>
            <div class="dashboard-description">
                Uploaded and saved files
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="dashboard-card">
            <h4>Helmet Violations</h4>
            <div class="dashboard-number">Awaiting AI</div>
            <div class="dashboard-description">
                Model integration pending
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown("""
        <div class="dashboard-card">
            <h4>Phone Violations</h4>
            <div class="dashboard-number">Awaiting AI</div>
            <div class="dashboard-description">
                Model integration pending
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col4:

        st.markdown("""
        <div class="dashboard-card">
            <h4>Total Violations</h4>
            <div class="dashboard-number">Awaiting AI</div>
            <div class="dashboard-description">
                Actual results pending
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    # Recent Evidence

    st.subheader("Recent Evidence")

    if st.session_state.history:

        recent_records = [
            {
                key: value
                for key, value in item.items()
                if key != "Path"
            }
            for item in reversed(st.session_state.history[-5:])
        ]

        st.dataframe(
            recent_records,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No evidence available yet. "
            "Upload an image or video from Detection Workspace."
        )

    st.divider()

    # Module Status

    st.subheader("Detection Modules Status")

    module1, module2 = st.columns(2)

    with module1:

        st.markdown("""
        <div class="result-card">
            <h4>Helmet Detection</h4>
            <div class="result-status">
                Waiting for model integration
            </div>
            <div class="result-note">
                Responsible for checking helmet compliance.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with module2:

        st.markdown("""
        <div class="result-card">
            <h4>Mobile Phone Detection</h4>
            <div class="result-status">
                Waiting for model integration
            </div>
            <div class="result-note">
                Responsible for checking mobile phone use.
            </div>
        </div>
        """, unsafe_allow_html=True)

# ==========================================
# DETECTION WORKSPACE
# ==========================================

elif page == "Detection Workspace":

    st.title("Detection Workspace")

    st.caption(
        "Upload traffic images or videos for analysis."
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

        preview_col, settings_col = st.columns([3, 2])

        with preview_col:

            st.subheader("Media Preview")

            if media_type == "Image":

                st.image(
                    file_bytes,
                    use_container_width=True
                )

            else:

                st.video(file_bytes)

        with settings_col:

            st.subheader("Selected Settings")

            st.write("Detection:", detection_type)

            st.write(
                "Confidence:",
                f"{confidence * 100:.0f}%"
            )

            st.write("Input Type:", media_type)

            st.write("File Name:", uploaded_file.name)

            st.download_button(
                "Download Original Media",
                data=file_bytes,
                file_name=uploaded_file.name,
                mime=uploaded_file.type or "application/octet-stream",
                use_container_width=True
            )

        st.divider()

        # Evidence Management

        st.subheader("Evidence Management")

        if st.button(
            "Save Uploaded Evidence",
            use_container_width=True
        ):

            saved_name = save_evidence(
                uploaded_file,
                detection_type,
                confidence,
                media_type
            )

            st.success(
                f"Evidence saved successfully: {saved_name}"
            )

        st.divider()

        # AI Results

        st.subheader("AI Detection Results")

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
<h4>Helmet Detection</h4>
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
<h4>Mobile Phone Detection</h4>
<div class="result-status">{phone_status}</div>
<div class="result-note">
Checks whether the rider is using a mobile phone.
Actual detection will appear after model integration.
</div>
</div>""",
                unsafe_allow_html=True
            )

        st.warning(
            "AI detection is not connected yet. "
            "These panels show module status only. "
            "No actual violation result has been generated."
        )

    else:

        st.info(
            "Please upload a traffic image or video to begin."
        )

# ==========================================
# EVIDENCE HISTORY
# ==========================================

elif page == "Evidence History":

    st.title("Evidence History")

    st.caption(
        "Review and download previously saved evidence."
    )

    if st.session_state.history:

        history_data = [
            {
                key: value
                for key, value in item.items()
                if key != "Path"
            }
            for item in reversed(st.session_state.history)
        ]

        st.dataframe(
            history_data,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Download Saved Evidence")

        for index, item in enumerate(
            reversed(st.session_state.history)
        ):

            evidence_path = Path(item["Path"])

            if evidence_path.exists():

                st.download_button(
                    label=f"Download {item['File']}",
                    data=evidence_path.read_bytes(),
                    file_name=item["File"],
                    key=f"download_{index}"
                )

    else:

        st.info(
            "No evidence saved yet. "
            "Go to Detection Workspace to upload media."
        )

# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "About Project":

    st.title("About E-Challan")

    st.write(
        "E-Challan is an academic project developed "
        "for reviewing traffic violations through "
        "computer vision."
    )

    st.divider()

    st.subheader("Project Modules")

    st.markdown("""
    - **Helmet Detection:** Identifies helmet non-compliance.
    - **Phone Detection:** Identifies mobile phone use.
    - **User Interface:** Provides media upload and result review.
    - **Evidence Management:** Saves uploaded media for review.
    """)

    st.divider()

    st.subheader("Development Team")

    st.write("**Ayesha Tanveer:** User Interface")

    st.write(
        "**Muhammad Farhan Khalid:** Helmet Detection"
    )

    st.write("**Laiyba Tariq:** Phone Detection")

    st.divider()

    st.subheader("Technologies")

    st.write(
        "Python | Streamlit | YOLO | Computer Vision"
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
