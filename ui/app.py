
import streamlit as st
from pathlib import Path
from datetime import datetime
import base64
import textwrap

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


def render_html(content):
    st.markdown(
        textwrap.dedent(content).strip(),
        unsafe_allow_html=True
    )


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
        "Saved At": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
        "Path": str(save_path)
    }

    st.session_state.history.append(record)

    return save_name


# ==========================================
# LOAD LOGOS
# ==========================================

challan_img = get_image_base64(ECHALLAN_LOGO)
uni_img = get_image_base64(UNI_LOGO)

# ==========================================
# CUSTOM CSS
# ==========================================

render_html("""
<style>

/* MAIN HEADER */

[data-testid="stHeader"],
.stAppHeader {
    background-color: #f0faf3 !important;
    box-shadow: none !important;
}

[data-testid="stToolbar"] {
    visibility: visible !important;
    opacity: 1 !important;
}

/* HIDE DEPLOY AND THREE DOTS */

[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"],
#MainMenu,
footer {
    display: none !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

/* MAIN BACKGROUND */

.stApp {
    background-color: #f0faf3 !important;
    color: #173d29 !important;
}

.stMainBlockContainer {
    max-width: 1400px;
    padding-top: 1.5rem;
    position: relative;
    z-index: 1;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    display: block !important;
    visibility: visible !important;
    background-color: #e0f3e5 !important;
    border-right: 1px solid #b9d8c2;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #123e25 !important;
    font-weight: 700 !important;
}

/* SIDEBAR ARROW */

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    align-items: center !important;
    justify-content: center !important;
    width: 48px !important;
    height: 48px !important;
    min-width: 48px !important;
    background-color: #147a43 !important;
    border: 2px solid white !important;
    border-radius: 12px !important;
    box-shadow: 0 3px 10px rgba(0,0,0,0.22) !important;
}

[data-testid="stSidebarCollapseButton"] button svg,
[data-testid="stSidebarCollapsedControl"] button svg {
    width: 25px !important;
    height: 25px !important;
    color: white !important;
    fill: white !important;
    stroke: white !important;
}

[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover {
    background-color: #075b30 !important;
    transform: scale(1.08);
}

/* ==========================================
   SIDEBAR SELECTION TEXT
========================================== */

/* Sidebar headings */

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #075b30 !important;
    font-weight: 900 !important;
}

/* All sidebar labels */

[data-testid="stSidebar"] label {
    color: #104c2b !important;
    font-size: 15px !important;
    font-weight: 900 !important;
}

/* Navigation heading */

[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    color: #075b30 !important;
    font-size: 16px !important;
    font-weight: 900 !important;
}

/* Navigation option backgrounds */

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label {
    background: #ffffff !important;
    border: 1px solid #b6d9c0 !important;
    border-radius: 9px !important;
    padding: 8px 10px !important;
    margin-bottom: 6px !important;
    transition: all 0.2s ease;
}

/* Navigation option text */

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label p {
    color: #104c2b !important;
    font-size: 14px !important;
    font-weight: 850 !important;
}

/* Selected navigation option */

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: #c7ecd2 !important;
    border: 2px solid #16834a !important;
}

/* Dropdown box */

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #ffffff !important;
    border: 2px solid #16834a !important;
    border-radius: 10px !important;
    min-height: 44px !important;
}

/* Selected dropdown text */

[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #104c2b !important;
    font-size: 14px !important;
    font-weight: 850 !important;
}

/* Dropdown arrow */

[data-testid="stSidebar"] [data-baseweb="select"] svg {
    fill: #147a43 !important;
    color: #147a43 !important;
}

/* Dropdown menu */

[data-baseweb="popover"] {
    background-color: #ffffff !important;
}

[data-baseweb="menu"] {
    background-color: #ffffff !important;
}

[data-baseweb="menu"] li {
    color: #104c2b !important;
    font-weight: 800 !important;
}

/* Confidence slider label */

[data-testid="stSidebar"] [data-testid="stSlider"] label {
    color: #104c2b !important;
    font-size: 15px !important;
    font-weight: 900 !important;
}

/* Confidence slider value */

[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stThumbValue"] {
    color: #075b30 !important;
    font-weight: 900 !important;
}

/* Slider text */

[data-testid="stSidebar"] [data-testid="stSlider"] p {
    color: #104c2b !important;
    font-weight: 800 !important;
}

/* Input type radio options */

[data-testid="stSidebar"] [data-testid="stRadio"] p {
    color: #104c2b !important;
    font-weight: 800 !important;
}

/* Sidebar captions */

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #315c40 !important;
    font-size: 13px !important;
    font-weight: 700 !important;
}

/* WATERMARK */

.stApp::before {
    content: "";
    position: fixed;
    width: 520px;
    height: 520px;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background-repeat: no-repeat;
    background-position: center;
    background-size: contain;
    opacity: 0.075;
    pointer-events: none;
    z-index: 0;
}

/* GENERAL TEXT */

.stApp p,
.stApp li,
.stApp label {
    color: #263f30 !important;
    font-weight: 600;
}

h1, h2, h3, h4 {
    color: #105d35 !important;
    font-weight: 800 !important;
}

[data-testid="stCaptionContainer"] {
    color: #405b49 !important;
}

/* HEADER TITLE */

.main-title {
    text-align: center;
    font-size: 46px;
    font-weight: 900;
    letter-spacing: 5px;
    color: #126438;
    text-shadow: 1px 2px 3px rgba(20,80,40,0.12);
    margin-bottom: 5px;
}

.main-subtitle {
    text-align: center;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #456d53;
}

/* ==========================================
   BOTH ROTATING LOGOS
========================================== */

/* University Logo */

.uni-logo img {
    width: 100px;
    height: 100px;
    object-fit: contain;
    opacity: 0.65;
    animation: universitySpin 18s linear infinite;
    transform-style: preserve-3d;
}

/* E-Challan Logo */

.header-logo img {
    width: 100px;
    height: 100px;
    object-fit: contain;
    animation: universitySpin 18s linear infinite;
    transform-style: preserve-3d;
}

/* Shared Rotation Animation */

@keyframes universitySpin {
    from {
        transform: rotateY(0deg);
    }

    to {
        transform: rotateY(360deg);
    }
}

/* INPUT FIELDS */

div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #173d28 !important;
}

div[data-baseweb="select"] span {
    color: #173d28 !important;
}

input, textarea {
    color: #173d28 !important;
}

/* ==========================================
   COLOURED FILE UPLOADER
========================================== */

[data-testid="stFileUploader"] {
    background: linear-gradient(
        135deg,
        #e0f6e7,
        #c9efd5
    ) !important;

    border: 2px dashed #16834a !important;
    border-radius: 16px !important;
    padding: 20px !important;
    box-shadow: 0 4px 14px rgba(20,100,55,0.10);
}

/* Upload label */

[data-testid="stFileUploader"] label {
    color: #075b30 !important;
    font-size: 17px !important;
    font-weight: 800 !important;
}

/* Inner dropzone */

[data-testid="stFileUploaderDropzone"] {
    background: linear-gradient(
        135deg,
        #d5f2df,
        #bce9ca
    ) !important;

    border: 2px dashed #16834a !important;
    border-radius: 13px !important;
    min-height: 145px !important;
}

/* All upload instructions */

[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] div {
    color: #104c2b !important;
    opacity: 1 !important;
    font-weight: 700 !important;
}

/* Drag and drop text */

[data-testid="stFileUploaderDropzoneInstructions"] {
    color: #104c2b !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] small {
    color: #104c2b !important;
    font-size: 15px !important;
    font-weight: 800 !important;
}

/* Browse files button */

[data-testid="stFileUploaderDropzone"] button {
    background-color: #147a43 !important;
    color: #ffffff !important;
    border: 2px solid #0e6335 !important;
    border-radius: 9px !important;
    font-weight: 800 !important;
    padding: 7px 18px !important;
}

[data-testid="stFileUploaderDropzone"] button * {
    color: #ffffff !important;
}

[data-testid="stFileUploaderDropzone"] button:hover {
    background-color: #075b30 !important;
}

/* UPLOAD ICON */

[data-testid="stFileUploaderDropzone"] svg {
    color: #147a43 !important;
    fill: #147a43 !important;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background-color: #16834a !important;
    color: #ffffff !important;
    border: 1px solid #106637 !important;
    border-radius: 9px;
    min-height: 44px;
    font-weight: 800 !important;
}

.stButton > button p,
.stDownloadButton > button p {
    color: #ffffff !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #0d6336 !important;
    transform: translateY(-2px);
}

/* DASHBOARD CARDS */

.dashboard-card {
    background-color: #ffffff;
    border: 1px solid #c8dfcf;
    border-left: 5px solid #27834b;
    border-radius: 14px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 3px 10px rgba(20,70,40,0.07);
    transition: transform 0.3s ease,
                box-shadow 0.3s ease;
}

.dashboard-card:hover {
    transform: translateY(-8px);
    border-color: #16834a;
    box-shadow: 0 12px 25px rgba(20,100,55,0.18);
}

.dashboard-card h4 {
    color: #104c2b !important;
    font-weight: 800 !important;
    margin: 0 0 12px 0;
    font-size: 17px;
}

.dashboard-number {
    font-size: 25px;
    font-weight: 800;
    color: #08743c !important;
}

.dashboard-description {
    font-size: 13px;
    color: #344b3b !important;
    font-weight: 600;
}

/* DETECTION CARDS */

.result-card {
    background-color: #ffffff;
    border: 1px solid #c8dfcf;
    border-left: 6px solid #27834b;
    border-radius: 12px;
    padding: 20px;
    min-height: 155px;
    box-shadow: 0 3px 10px rgba(20,70,40,0.07);
}

.result-card h4 {
    color: #104c2b !important;
    font-size: 20px;
    font-weight: 800 !important;
    margin-bottom: 15px;
}

.result-status {
    color: #104c2b !important;
    font-size: 16px;
    font-weight: 800 !important;
    margin-bottom: 10px;
}

.result-note {
    color: #263f30 !important;
    font-size: 14px;
    line-height: 1.6;
    font-weight: 600;
}

/* METRICS */

[data-testid="stMetric"] {
    background-color: #ffffff !important;
    border: 1px solid #c5dfcc;
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 3px 10px rgba(20,70,40,0.07);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #17472c !important;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 10px;
}

[data-testid="stAlert"] p {
    color: #263d2e !important;
    font-weight: 700 !important;
}

/* DATAFRAME */

[data-testid="stDataFrame"] {
    background-color: #ffffff;
    border-radius: 10px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #294b36;
    padding: 25px;
    border-top: 1px solid #cbded0;
    margin-top: 30px;
    font-weight: 600;
}

</style>
""")

# ==========================================
# APPLY WATERMARK
# ==========================================

if challan_img:
    render_html(f"""
    <style>
    .stApp::before {{
        background-image:
        url("data:image/png;base64,{challan_img}");
    }}
    </style>
    """)

# ==========================================
# HEADER
# ==========================================

col1, col2, col3 = st.columns([1, 4, 1])

with col1:

    if uni_img:
        render_html(f"""
        <div class="uni-logo">
            <img src="data:image/jpeg;base64,{uni_img}">
        </div>
        """)
    else:
        st.caption("University Logo")

with col2:

    render_html("""
    <div class="main-title">E-CHALLAN</div>
    <div class="main-subtitle">
        SMART TRAFFIC MANAGEMENT SYSTEM
    </div>
    """)

with col3:

    if challan_img:
        render_html(f"""
        <div class="header-logo">
            <img src="data:image/png;base64,{challan_img}">
        </div>
        """)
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

        render_html(f"""
        <div class="dashboard-card">
            <h4>Total Evidence</h4>
            <div class="dashboard-number">{total_evidence}</div>
            <div class="dashboard-description">
                Uploaded and saved files
            </div>
        </div>
        """)

    with col2:

        render_html("""
        <div class="dashboard-card">
            <h4>Helmet Violations</h4>
            <div class="dashboard-number">Awaiting AI</div>
            <div class="dashboard-description">
                Model integration pending
            </div>
        </div>
        """)

    with col3:

        render_html("""
        <div class="dashboard-card">
            <h4>Phone Violations</h4>
            <div class="dashboard-number">Awaiting AI</div>
            <div class="dashboard-description">
                Model integration pending
            </div>
        </div>
        """)

    with col4:

        render_html("""
        <div class="dashboard-card">
            <h4>Total Violations</h4>
            <div class="dashboard-number">Awaiting AI</div>
            <div class="dashboard-description">
                Actual results pending
            </div>
        </div>
        """)

    st.write("")
    st.divider()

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

    st.subheader("Detection Modules Status")

    module1, module2 = st.columns(2)

    with module1:

        render_html("""
        <div class="result-card">
            <h4>Helmet Detection</h4>
            <div class="result-status">
                Waiting for model integration
            </div>
            <div class="result-note">
                Responsible for checking helmet compliance.
            </div>
        </div>
        """)

    with module2:

        render_html("""
        <div class="result-card">
            <h4>Mobile Phone Detection</h4>
            <div class="result-status">
                Waiting for model integration
            </div>
            <div class="result-note">
                Responsible for checking mobile phone use.
            </div>
        </div>
        """)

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
            st.write("Confidence:", f"{confidence * 100:.0f}%")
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

            render_html(f"""
            <div class="result-card">
                <h4>Helmet Detection</h4>
                <div class="result-status">{helmet_status}</div>
                <div class="result-note">
                    Checks whether the rider is wearing a helmet.
                    Actual detection will appear after model integration.
                </div>
            </div>
            """)

        with result_col2:

            render_html(f"""
            <div class="result-card">
                <h4>Mobile Phone Detection</h4>
                <div class="result-status">{phone_status}</div>
                <div class="result-note">
                    Checks whether the rider is using a mobile phone.
                    Actual detection will appear after model integration.
                </div>
            </div>
            """)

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

render_html("""
<div class="footer">
    <b>E-Challan Smart Traffic Management System</b>
    <br>
    University of Narowal | Department of Computer Science
    <br>
    <small>Academic Project</small>
</div>
""")
