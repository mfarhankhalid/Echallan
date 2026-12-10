
import streamlit as st
from pathlib import Path
from datetime import datetime
import base64
import textwrap
import cv2
import io
from PIL import Image

from helmet_detection.detect import detect_helmet
from phone_detection.detect import detect_phone
from shared import config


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

OUTPUTS = BASE_DIR / "outputs"
EVIDENCE_DIR = OUTPUTS / "uploads"

ASSETS = BASE_DIR / "ui" / "assets"

UNI_LOGO = ASSETS / "narowal_logo.jpeg"
ECHALLAN_LOGO = ASSETS / "echallan_logo.png"

EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# SESSION STATE
# ==========================================

if "history" not in st.session_state:
    st.session_state.history = []

if "last_detection" not in st.session_state:
    st.session_state.last_detection = None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_image_base64(path, remove_white=False, remove_black=False):

    if not path.exists():
        return None

    image = Image.open(path).convert("RGBA")
    pixels = image.load()

    for y in range(image.height):
        for x in range(image.width):

            r, g, b, a = pixels[x, y]

            if remove_white and r > 235 and g > 235 and b > 235:
                pixels[x, y] = (r, g, b, 0)

            elif remove_black and r < 45 and g < 45 and b < 45:
                pixels[x, y] = (r, g, b, 0)

    buffer = io.BytesIO()
    image.save(buffer, format="PNG")

    return base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")


def render_html(content):

    st.markdown(
        textwrap.dedent(content).strip(),
        unsafe_allow_html=True
    )


def create_combined_video(video_path, detections, output_path):

    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        raise ValueError("Unable to open original video.")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if fps <= 0:
        fps = 25.0

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    writer = cv2.VideoWriter(
        str(output_path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():
        cap.release()
        raise ValueError("Unable to create combined annotated video.")

    frame_detections = {}

    for detection in detections:

        frame_no = detection["frame"]

        frame_detections.setdefault(
            frame_no, []
        ).append(detection)

    frame_number = 0

    try:

        while True:

            success, frame = cap.read()

            if not success:
                break

            for detection in frame_detections.get(frame_number, []):

                x1, y1, x2, y2 = map(
                    int, detection["box"]
                )

                label = detection["label"]
                score = detection["conf"]

                if label.lower() == "phone":

                    color = (0, 0, 255)
                    display_label = "Phone"

                else:

                    color = (0, 160, 0)

                    display_label = (
                        str(label).replace("_", " ").title()
                    )

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    f"{display_label} {score:.2f}",
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )

            writer.write(frame)
            frame_number += 1

    finally:

        cap.release()
        writer.release()

    return str(output_path)


def get_detection_totals():

    helmet_total = sum(
        item.get("Helmet Detections", 0)
        for item in st.session_state.history
    )

    phone_total = sum(
        item.get("Phone Detections", 0)
        for item in st.session_state.history
    )

    return helmet_total, phone_total


# ==========================================
# LOAD LOGOS
# ==========================================

challan_img = get_image_base64(ECHALLAN_LOGO)

uni_img = get_image_base64(
    UNI_LOGO,
    remove_black=True
)


# ==========================================
# CUSTOM CSS
# ==========================================

render_html("""
<style>

/* GLOBAL FONT */

.stApp,
.stApp p,
.stApp li,
.stApp label,
.stApp button,
.stApp input,
.stApp textarea,
.stApp select {
    font-family: "Segoe UI", Arial, sans-serif !important;
}


/* MAIN HEADER */

[data-testid="stHeader"],
.stAppHeader {
    background-color: #f0faf3 !important;
    box-shadow: none !important;
}


/* HIDE DEPLOY BUTTON */

[data-testid="stAppDeployButton"],
.stDeployButton {
    display: none !important;
    visibility: hidden !important;
}


/* KEEP OTHER TOOLBAR CONTROLS */

[data-testid="stToolbar"] {
    visibility: visible !important;
    opacity: 1 !important;
}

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
    color: #193b29 !important;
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

[data-testid="stSidebar"] label {
    font-size: 15px !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] p {
    color: #104c2b !important;
    font-weight: 800 !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label {
    background: #ffffff !important;
    border: 1px solid #b6d9c0 !important;
    border-radius: 9px !important;
    padding: 8px 10px !important;
    margin-bottom: 6px !important;
    transition: all 0.25s ease !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:hover {
    background: #d2f0dc !important;
    border-color: #16834a !important;
    transform: translateX(4px);
}

[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: #c7ecd2 !important;
    border: 2px solid #16834a !important;
}


/* SIDEBAR SELECT */

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #ffffff !important;
    border: 2px solid #16834a !important;
    border-radius: 10px !important;
    min-height: 44px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #104c2b !important;
    font-weight: 800 !important;
}


/* SIDEBAR THREE DOTS */

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button {
    background-color: #147a43 !important;
    border: 2px solid white !important;
    border-radius: 12px !important;
    width: 48px !important;
    height: 48px !important;
    position: relative !important;
    transition: all 0.25s ease !important;
}

/* Hide original arrow */

[data-testid="stSidebarCollapseButton"] button svg,
[data-testid="stSidebarCollapsedControl"] button svg {
    display: none !important;
    visibility: hidden !important;
}

/* Show three dots */

[data-testid="stSidebarCollapseButton"] button::after,
[data-testid="stSidebarCollapsedControl"] button::after {
    content: "•••" !important;
    color: #ffffff !important;
    font-size: 20px !important;
    font-weight: 900 !important;
    letter-spacing: 2px !important;
    position: absolute !important;
    top: 50% !important;
    left: 50% !important;
    transform: translate(-50%, -50%) !important;
    line-height: 1 !important;
}

[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover {
    background-color: #0b6335 !important;
    transform: scale(1.08) !important;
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
    color: #193b29 !important;
    font-size: 15px !important;
    line-height: 1.7 !important;
    font-weight: 500 !important;
}

h1, h2, h3, h4 {
    color: #105d35 !important;
    font-family: "Segoe UI", Arial, sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: 0.3px;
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


/* LOGOS */

.uni-logo,
.header-logo {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 100%;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

/* University logo only rotates */

.uni-logo img {
    width: 100px;
    height: 100px;
    object-fit: contain;
    animation: universitySpin 18s linear infinite;
    transform-style: preserve-3d;
    opacity: 1;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

/* E-Challan logo stays still */

.header-logo img {
    width: 100px;
    height: 100px;
    object-fit: contain;
    animation: none !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

@keyframes universitySpin {
    from {
        transform: rotateY(0deg);
    }
    to {
        transform: rotateY(360deg);
    }
}


/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: linear-gradient(
        135deg,
        #e0f6e7,
        #c9efd5
    ) !important;
    border: 2px dashed #16834a !important;
    border-radius: 16px !important;
    padding: 20px !important;
}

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

[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] small {
    color: #104c2b !important;
    opacity: 1 !important;
    font-weight: 700 !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background-color: #147a43 !important;
    color: white !important;
    border: 2px solid #0e6335 !important;
    border-radius: 9px !important;
    font-weight: 800 !important;
}


/* ALL BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        135deg,
        #16834a,
        #106637
    ) !important;

    color: #ffffff !important;
    border: 1px solid #106637 !important;
    border-radius: 10px !important;
    min-height: 44px !important;

    font-family: "Segoe UI", Arial, sans-serif !important;
    font-weight: 800 !important;

    transition: all 0.3s ease-in-out !important;

    box-shadow: 0 3px 8px rgba(20,70,40,0.15) !important;
}

.stButton > button p,
.stDownloadButton > button p {
    color: #ffffff !important;
}

/* BUTTON HOVER */

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(
        135deg,
        #22a45e,
        #08743c
    ) !important;

    color: #ffffff !important;

    transform: translateY(-4px) scale(1.02) !important;

    box-shadow: 0 8px 18px rgba(10,100,50,0.30) !important;

    border: 1px solid #075b30 !important;
}

.stButton > button:hover p,
.stDownloadButton > button:hover p {
    color: #ffffff !important;
}

/* BUTTON CLICK */

.stButton > button:active,
.stDownloadButton > button:active {
    transform: scale(0.97) !important;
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
    transition: all 0.3s ease-in-out;
    cursor: pointer;
}

.dashboard-card:hover {
    transform: translateY(-7px);
    box-shadow: 0 10px 22px rgba(20,90,45,0.18);
    border-left: 7px solid #08743c;
    background-color: #f8fffa;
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


/* RESULT CARDS */

.result-card {
    background-color: #ffffff;
    border: 1px solid #c8dfcf;
    border-left: 6px solid #27834b;
    border-radius: 12px;
    padding: 20px;
    min-height: 155px;
    box-shadow: 0 3px 10px rgba(20,70,40,0.07);
    transition: all 0.3s ease-in-out;
}

.result-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 9px 20px rgba(20,90,45,0.16);
    border-left: 8px solid #08743c;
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
    transition: all 0.3s ease !important;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 18px rgba(20,90,45,0.15);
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

col1, col2, col3 = st.columns(
    [1, 4, 1],
    vertical_alignment="center"
)

# UNIVERSITY LOGO - LEFT SIDE

with col1:

    if uni_img:

        render_html(f"""
        <div class="uni-logo">
            <img src="data:image/png;base64,{uni_img}">
        </div>
        """)

    else:

        st.caption("University Logo")


# CENTER TITLE

with col2:

    render_html("""
    <div class="main-title">E-CHALLAN</div>
    <div class="main-subtitle">
        SMART TRAFFIC MANAGEMENT SYSTEM
    </div>
    """)


# E-CHALLAN LOGO - RIGHT SIDE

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

# Only video input is enabled
media_type = "Video"

st.sidebar.divider()

st.sidebar.success("AI Models Connected")

st.sidebar.caption(
    "Helmet threshold: 0.40 | Phone threshold: 0.15"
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

    helmet_total, phone_total = get_detection_totals()

    total_violations = helmet_total + phone_total

    st.markdown("### Traffic Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        render_html(f"""
        <div class="dashboard-card">
            <h4>Total Evidence</h4>
            <div class="dashboard-number">{total_evidence}</div>
            <div class="dashboard-description">
                Processed and saved videos
            </div>
        </div>
        """)

    with col2:

        render_html(f"""
        <div class="dashboard-card">
            <h4>Helmet Detections</h4>
            <div class="dashboard-number">{helmet_total}</div>
            <div class="dashboard-description">
                Helmet model detections
            </div>
        </div>
        """)

    with col3:

        render_html(f"""
        <div class="dashboard-card">
            <h4>Phone Detections</h4>
            <div class="dashboard-number">{phone_total}</div>
            <div class="dashboard-description">
                Mobile phone detections
            </div>
        </div>
        """)

    with col4:

        render_html(f"""
        <div class="dashboard-card">
            <h4>Total Detections</h4>
            <div class="dashboard-number">{total_violations}</div>
            <div class="dashboard-description">
                Combined model detections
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
            for item in reversed(
                st.session_state.history[-5:]
            )
        ]

        st.dataframe(
            recent_records,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No evidence available yet. "
            "Upload a video from Detection Workspace."
        )

    st.divider()

    st.subheader("Detection Modules Status")

    module1, module2 = st.columns(2)

    with module1:

        render_html("""
        <div class="result-card">
            <h4>Helmet Detection</h4>
            <div class="result-status">
                Model Connected
            </div>
            <div class="result-note">
                Checks helmet compliance in traffic videos.
            </div>
        </div>
        """)

    with module2:

        render_html("""
        <div class="result-card">
            <h4>Mobile Phone Detection</h4>
            <div class="result-status">
                Model Connected
            </div>
            <div class="result-note">
                Detects mobile phones in traffic videos.
            </div>
        </div>
        """)


# ==========================================
# DETECTION WORKSPACE
# ==========================================

elif page == "Detection Workspace":

    st.title("Detection Workspace")

    st.caption(
        "Upload traffic videos for helmet and mobile phone detection."
    )

    # Video-only input

    uploaded_file = st.file_uploader(
        "Choose Traffic Video",
        type=["mp4", "mov", "avi"],
        key="video_upload"
    )

    if uploaded_file:

        st.success("Video uploaded successfully!")

        file_bytes = uploaded_file.getvalue()

        preview_col, settings_col = st.columns([3, 2])

        with preview_col:

            st.subheader("Original Video")
            st.video(file_bytes)

        with settings_col:

            st.subheader("Selected Settings")

            st.write("Detection:", detection_type)
            st.write("Input Type:", "Video")
            st.write("File Name:", uploaded_file.name)

            st.write("Helmet confidence: 0.40")
            st.write("Phone confidence: 0.15")

            st.download_button(
                "Download Original Video",
                data=file_bytes,
                file_name=uploaded_file.name,
                mime=uploaded_file.type or "video/mp4",
                use_container_width=True
            )

        st.divider()

        st.subheader("AI Detection")

        if st.button(
            "Run AI Detection",
            use_container_width=True
        ):

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            safe_name = Path(
                uploaded_file.name
            ).name

            input_path = (
                EVIDENCE_DIR
                / f"{timestamp}_{safe_name}"
            )

            input_path.write_bytes(file_bytes)

            try:

                with st.spinner(
                    "AI models are processing your video. Please wait..."
                ):

                    all_detections = []

                    helmet_count = 0
                    phone_count = 0
                    total_frames = 0

                    # HELMET DETECTION

                    if detection_type in [
                        "Helmet Detection",
                        "Both"
                    ]:

                        st.write(
                            "Running Helmet Detection..."
                        )

                        helmet_frames = detect_helmet(
                            input_path,
                            conf=0.40
                        )

                        for frame_result in helmet_frames:

                            frame_no = frame_result["frame_index"]

                            total_frames = max(
                                total_frames,
                                frame_no + 1
                            )

                            for detection in frame_result["detections"]:

                                all_detections.append({
                                    "frame": frame_no,
                                    "label": detection["label"],
                                    "conf": detection["confidence"],
                                    "box": detection["bbox"]
                                })

                                helmet_count += 1

                    # PHONE DETECTION

                    if detection_type in [
                        "Phone Detection",
                        "Both"
                    ]:

                        st.write(
                            "Running Phone Detection..."
                        )

                        phone_frames = detect_phone(
                            input_path,
                            conf=0.15
                        )

                        for frame_result in phone_frames:

                            frame_no = frame_result["frame_index"]

                            total_frames = max(
                                total_frames,
                                frame_no + 1
                            )

                            for detection in frame_result["detections"]:

                                all_detections.append({
                                    "frame": frame_no,
                                    "label": "phone",
                                    "conf": detection["confidence"],
                                    "box": detection["bbox"]
                                })

                                phone_count += 1

                    # CREATE ANNOTATED VIDEO

                    annotated_path = (
                        EVIDENCE_DIR
                        / f"{timestamp}_annotated.mp4"
                    )

                    create_combined_video(
                        input_path,
                        all_detections,
                        annotated_path
                    )

                    # SAVE HISTORY RECORD

                    record = {
                        "File": annotated_path.name,
                        "Type": "Video",
                        "Detection": detection_type,
                        "Confidence": (
                            "Helmet: 0.40 | Phone: 0.15"
                        ),
                        "Helmet Detections": helmet_count,
                        "Phone Detections": phone_count,
                        "Total Frames": total_frames,
                        "Saved At": datetime.now().strftime(
                            "%d-%m-%Y %H:%M:%S"
                        ),
                        "Path": str(annotated_path)
                    }

                    st.session_state.history.append(record)

                    st.session_state.last_detection = {
                        "video_path": str(annotated_path),
                        "helmet_count": helmet_count,
                        "phone_count": phone_count,
                        "total_frames": total_frames,
                        "detection_type": detection_type,
                        "input_name": uploaded_file.name
                    }

                st.success(
                    "Video detection completed successfully!"
                )

            except Exception as error:

                st.error(
                    f"Detection failed: {error}"
                )

        # DISPLAY RESULTS

        last_result = st.session_state.last_detection

        if (
            last_result
            and last_result["input_name"] == uploaded_file.name
            and last_result["detection_type"] == detection_type
        ):

            result_path = Path(
                last_result["video_path"]
            )

            if result_path.exists():

                st.divider()

                st.subheader("AI Detection Results")

                st.success(
                    "Annotated video is ready."
                )

                st.video(str(result_path))

                metric1, metric2, metric3 = st.columns(3)

                metric1.metric(
                    "Helmet Detections",
                    last_result["helmet_count"]
                )

                metric2.metric(
                    "Phone Detections",
                    last_result["phone_count"]
                )

                metric3.metric(
                    "Total Frames",
                    last_result["total_frames"]
                )

                st.download_button(
                    "Download Annotated Video",
                    data=result_path.read_bytes(),
                    file_name=result_path.name,
                    mime="video/mp4",
                    use_container_width=True
                )

            else:

                st.warning(
                    "The annotated video file could not be found."
                )

    else:

        st.info(
            "Please upload a traffic video to begin detection."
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
            for item in reversed(
                st.session_state.history
            )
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
                    key=f"download_{index}",
                    use_container_width=True
                )

            else:

                st.warning(
                    f"File not found: {item['File']}"
                )

    else:

        st.info(
            "No evidence saved yet. "
            "Go to Detection Workspace to upload a video."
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
    - **User Interface:** Provides video upload and result review.
    - **Evidence Management:** Saves annotated videos for review.
    """)

    st.divider()

    st.subheader("Development Team")

    st.write("**Ayesha Tanveer:** User Interface")
    st.write("**Muhammad Farhan Khalid:** Helmet Detection")
    st.write("**Laiyba Tariq:** Phone Detection")

    st.divider()

    st.subheader("Technologies")

    st.write(
        "Python | Streamlit | YOLO | OpenCV | Computer Vision"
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
