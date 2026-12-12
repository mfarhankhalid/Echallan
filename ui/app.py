import streamlit as st
import os
import sqlite3
import datetime
import cv2
import torch
import pandas as pd
from PIL import Image
from shared import config
from helmet_detection.detect import model as raw_helmet_model
from ultralytics import YOLO

# ==========================================
# 1. PAGE CONFIG & EXECUTIVE ZERO-SCROLL CSS
# ==========================================
st.set_page_config(
    page_title="AI E-Challan System — University of Narowal",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
/* Strict Single-Viewport Lock - Zero Scrolling */
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main {
    height: 100vh !important;
    max-height: 100vh !important;
    overflow: hidden !important;
    background-color: #F5F4EE !important;
    color: #0E4722 !important;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
}

header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stSidebar"] {
    display: none !important;
}

.block-container {
    padding: 0 !important;
    margin: 0 !important;
    max-width: 100% !important;
    height: 100vh !important;
    max-height: 100vh !important;
    overflow: hidden !important;
}

/* Remove outer horizontal gap between Left Dark Rail & Right Canvas */
.block-container > div > div > div[data-testid="stHorizontalBlock"] {
    gap: 0 !important;
}

div[data-testid="stColumn"]:nth-child(2) > div[data-testid="stVerticalBlock"],
div[data-testid="column"]:nth-child(2) > div[data-testid="stVerticalBlock"] {
    gap: 0.55rem !important;
}

/* =========================================================
   LEFT DARK FOREST GREEN NAVIGATION RAIL
   ========================================================= */
.block-container > div > div > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child,
.block-container > div > div > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:first-child {
    background: linear-gradient(180deg, #073818 0%, #0E5025 52%, #063014 100%) !important;
    height: 100vh !important;
    max-height: 100vh !important;
    padding: 16px 14px 14px 14px !important;
    border-right: 2.5px solid #C9A44C !important;
    box-shadow: 4px 0 18px rgba(0, 0, 0, 0.16) !important;
}

.block-container > div > div > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child div[data-testid="stVerticalBlock"],
.block-container > div > div > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:first-child div[data-testid="stVerticalBlock"] {
    gap: 0.36rem !important;
}

/* Clean white rounded badge behind University Logo */
div[data-testid="stColumn"]:first-child div[data-testid="stImage"],
div[data-testid="column"]:first-child div[data-testid="stImage"] {
    background: #FFFFFF;
    padding: 5px;
    border-radius: 12px;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.22);
}

.nav-uni-title {
    color: #FFFFFF !important;
    font-family: Georgia, 'Times New Roman', serif;
    font-weight: 700;
    font-size: 0.94rem;
    text-align: center;
    letter-spacing: 0.8px;
    line-height: 1.28;
    margin-top: 4px;
    margin-bottom: 12px !important;
    padding-bottom: 11px !important;
    border-bottom: 1px solid rgba(201, 164, 76, 0.42);
}

/* Inactive Navigation Buttons inside Dark Green Sidebar */
div[data-testid="stColumn"]:first-child button[kind="secondary"],
div[data-testid="column"]:first-child button[kind="secondary"] {
    background: transparent !important;
    background-color: transparent !important;
    color: #E6F4EB !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 0.44rem 0.85rem !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
    width: 100% !important;
    box-shadow: none !important;
    transition: all 0.16s ease !important;
}
div[data-testid="stColumn"]:first-child button[kind="secondary"]:hover,
div[data-testid="column"]:first-child button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.12) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(201, 164, 76, 0.4) !important;
}

/* Active Nav Pill - Cleanly separated from divider line */
div[data-testid="stColumn"]:first-child button[kind="primary"],
div[data-testid="column"]:first-child button[kind="primary"] {
    background: linear-gradient(135deg, #24783B 0%, #34984F 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.45) !important;
    border-radius: 10px !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 0.44rem 0.85rem !important;
    font-size: 0.84rem !important;
    font-weight: 700 !important;
    width: 100% !important;
    margin-top: 2px !important;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.25) !important;
}

.sidebar-tagline {
    text-align: center;
    color: #F2DC9B !important;
    font-family: Georgia, 'Times New Roman', serif;
    font-style: italic;
    font-size: 0.90rem;
    line-height: 1.3;
    padding-top: 10px;
    border-top: 1px solid rgba(201, 164, 76, 0.35);
    margin-top: 10px;
}
.sidebar-swoosh {
    height: 3px;
    width: 78%;
    margin: 5px auto 0 auto;
    background: linear-gradient(90deg, transparent, #C9A44C, transparent);
    border-radius: 50%;
}

/* =========================================================
   RIGHT MAIN CANVAS AREA
   ========================================================= */
.block-container > div > div > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(2),
.block-container > div > div > div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:nth-child(2) {
    height: 100vh !important;
    max-height: 100vh !important;
    overflow: hidden !important;
    padding: 0 !important;
    background-color: #F5F4EE !important;
}

/* Top Header Banner - Cleanly titled AI E-Challan System */
.top-banner {
    background: linear-gradient(90deg, #FFFFFF 0%, #EBF3E8 65%, #DCEBD8 100%);
    border-bottom: 3px solid #C9A44C;
    padding: 10px 26px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 0 !important;
    box-shadow: 0 2px 10px rgba(14, 71, 34, 0.05);
}
.top-banner h1 {
    color: #0B4620 !important;
    margin: 0 !important;
    font-size: 1.44rem !important;
    font-weight: 800 !important;
    letter-spacing: 0.2px;
}
.top-banner p {
    color: #2E523A;
    font-style: italic;
    margin: 1px 0 0 0;
    font-size: 0.84rem;
    font-weight: 500;
}
.status-online-pill {
    background: #0E4F24;
    color: #FFFFFF;
    padding: 5px 15px;
    border-radius: 25px;
    font-size: 0.80rem;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    box-shadow: 0 3px 10px rgba(14, 79, 36, 0.22);
}
.online-dot {
    width: 9px;
    height: 9px;
    background: #4ADE80;
    border-radius: 50%;
    box-shadow: 0 0 8px #4ADE80;
    display: inline-block;
}

/* Inner Workspace Container Padding */
.ws-container {
    padding: 2px 22px 0 22px;
}

/* White Feed Card via Streamlit Bordered Container */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DFDBD0 !important;
    border-radius: 14px !important;
    padding: 10px 15px !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.04) !important;
}

/* Large, Uncompressed Camera & Video Display Frame */
div[data-testid="stColumn"]:nth-child(2) div[data-testid="stImage"] {
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    background: #18201B !important;
    border-radius: 12px !important;
    padding: 4px !important;
    width: 100% !important;
}
div[data-testid="stColumn"]:nth-child(2) div[data-testid="stImage"] img {
    max-height: 274px !important;
    width: auto !important;
    max-width: 100% !important;
    border-radius: 8px !important;
    object-fit: contain !important;
}

.feed-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
}
.feed-title {
    font-size: 1.02rem;
    font-weight: 800;
    color: #0E4722;
}
.live-pill {
    background: #EBF7EE;
    color: #15803D;
    border: 1px solid #BBF7D0;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 700;
}
.live-pill.active {
    background: #FEF2F2;
    color: #DC2626;
    border-color: #FECACA;
}

/* =========================================================
   LOWER LINEAR / HORIZONTAL PROJECT TEAM CARD
   ========================================================= */
.team-row-card {
    background: #FFFFFF;
    border: 1px solid #E3DFD3;
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 3px 12px rgba(0, 0, 0, 0.04);
    margin-top: 8px;
}
.team-row-header {
    background: linear-gradient(90deg, #0D4B22 0%, #196633 100%);
    color: #FFFFFF;
    padding: 6px 14px;
    font-weight: 700;
    font-size: 0.85rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #C9A44C;
}
.team-row-grid {
    display: grid;
    grid-template-columns: 1fr 1.65fr 1.15fr 1fr;
    gap: 10px;
    padding: 8px 12px;
    align-items: stretch;
}
.team-tile {
    background: #EFF6EE;
    border: 1px solid #DCEAD9;
    border-radius: 10px;
    padding: 7px 11px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.team-tile-amber {
    background: #FDF8EA;
    border: 1px dashed #C9A44C;
    border-radius: 10px;
    padding: 7px 11px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.tile-lbl {
    font-size: 0.70rem;
    font-weight: 700;
    color: #166534;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 2px;
}
.tile-val {
    font-size: 0.86rem;
    font-weight: 800;
    color: #0B3B1C;
    line-height: 1.25;
}
.tile-sub {
    font-size: 0.76rem;
    font-weight: 600;
    color: #144726;
    line-height: 1.3;
}

/* =========================================================
   ACTION BUTTONS IN RIGHT WORKSPACE (BRIGHT GREEN & RED)
   ========================================================= */
div[data-testid="stColumn"]:nth-child(2) button[kind="primary"],
div[data-testid="column"]:nth-child(2) button[kind="primary"],
div[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #0F6A2E 0%, #168A3E 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 25px !important;
    font-weight: 700 !important;
    font-size: 0.84rem !important;
    padding: 0.40rem 1.1rem !important;
    width: 100% !important;
    box-shadow: 0 3px 10px rgba(15, 106, 46, 0.25) !important;
}
div[data-testid="stColumn"]:nth-child(2) button[kind="primary"]:hover,
div[data-testid="column"]:nth-child(2) button[kind="primary"]:hover {
    background: linear-gradient(135deg, #0B5223 0%, #127333 100%) !important;
    color: #FFFFFF !important;
}

div[data-testid="stColumn"]:nth-child(2) button[kind="secondary"],
div[data-testid="column"]:nth-child(2) button[kind="secondary"] {
    background: linear-gradient(135deg, #DC2626 0%, #EF4444 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 25px !important;
    font-weight: 700 !important;
    font-size: 0.84rem !important;
    padding: 0.40rem 1.1rem !important;
    width: 100% !important;
    box-shadow: 0 3px 10px rgba(220, 38, 38, 0.25) !important;
}
div[data-testid="stColumn"]:nth-child(2) button[kind="secondary"]:hover,
div[data-testid="column"]:nth-child(2) button[kind="secondary"]:hover {
    background: linear-gradient(135deg, #B91C1C 0%, #DC2626 100%) !important;
    color: #FFFFFF !important;
}

/* Challan Receipt Box */
.challan-box {
    background: #FFFFFF;
    border: 1.5px solid #0E4D24;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 0.82rem;
    line-height: 1.48;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. DATABASE SETUP (SQLite)
# ==========================================
DB_PATH = os.path.join(config.ROOT, "history.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, filename TEXT, details TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS challans
                 (challan_id TEXT PRIMARY KEY,
                  timestamp TEXT,
                  vehicle_type TEXT,
                  plate_number TEXT,
                  helmet_violations INTEGER,
                  phone_violations INTEGER,
                  fine_pkr INTEGER,
                  status TEXT)''')
    conn.commit()
    conn.close()

def save_to_history(filename, details):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO history (timestamp, filename, details) VALUES (?, ?, ?)", (now, filename, details))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT timestamp, filename, details FROM history ORDER BY id DESC LIMIT 15")
    rows = c.fetchall()
    conn.close()
    return rows

def save_challan(challan_id, vehicle_type, plate_number, helmet_v, phone_v, fine_pkr):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute('''INSERT INTO challans VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
              (challan_id, now, vehicle_type, plate_number, helmet_v, phone_v, fine_pkr, "UNPAID"))
    conn.commit()
    conn.close()

def get_challans():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT challan_id, timestamp, vehicle_type, plate_number, fine_pkr, status FROM challans ORDER BY timestamp DESC LIMIT 15")
    rows = c.fetchall()
    conn.close()
    return rows

init_db()

# Session State Initialization
defaults = {
    "active_page": "Dashboard",
    "helmet_count": 0,
    "phone_count": 0,
    "conf_slider": 0.35,
    "frame_skip": 3,
    "latest_challan": None,
    "cam_running": False,
    "vid_running": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ==========================================
# 3. CACHED & HARDWARE-ACCELERATED MODELS
# ==========================================
USE_HALF = torch.cuda.is_available()

@st.cache_resource
def get_models():
    phone_model_path = os.path.join(config.BASE_DIR, "phone_detection", "models", "best.pt")
    p_model = YOLO(phone_model_path)
    return raw_helmet_model, p_model

helmet_model, phone_model = get_models()

def resize_keep_aspect(frame, target_height=360):
    """Scales frame cleanly while preserving original aspect ratio (zero squishing)."""
    h, w = frame.shape[:2]
    if h == 0:
        return frame
    scale = target_height / float(h)
    new_w = int(w * scale)
    return cv2.resize(frame, (new_w, target_height), interpolation=cv2.INTER_AREA)

def run_fast_inference(frame, conf_thresh):
    """Runs fast aspect-preserving 416px inference for both Helmet & Phone models."""
    h_added, p_added = 0, 0
    proc = resize_keep_aspect(frame, target_height=360)

    # 1. Helmet Detection
    h_res = helmet_model.predict(
        source=proc, imgsz=416, conf=conf_thresh, half=USE_HALF, verbose=False
    )
    if h_res:
        r = h_res[0]
        proc = r.plot(font_size=0.45, line_width=2)
        for box in r.boxes:
            lbl = r.names[int(box.cls[0])].strip().lower()
            if "without" in lbl or "no_helmet" in lbl:
                h_added += 1

    # 2. Phone Detection (Confidence 0.15)
    p_res = phone_model.predict(
        source=proc, imgsz=416, classes=[67], conf=0.15, half=USE_HALF, verbose=False
    )
    if p_res and len(p_res[0].boxes) > 0:
        proc = p_res[0].plot(font_size=0.45, line_width=2)
        p_added += len(p_res[0].boxes)

    return proc, h_added, p_added

# ==========================================
# 4. TWO-COLUMN SHELL (LEFT NAV RAIL + MAIN WORKSPACE)
# ==========================================
nav_col, main_col = st.columns([0.92, 3.68])

# ------------------------------------------
# LEFT DARK FOREST GREEN NAVIGATION RAIL
# ------------------------------------------
with nav_col:
    base_dir = os.path.dirname(__file__)
    logo_path = next(
        (os.path.join(base_dir, f) for f in ["Logo.jpg", "logo.png"] if os.path.exists(os.path.join(base_dir, f))),
        None
    )

    if logo_path:
        l1, l2, l3 = st.columns([1, 1.35, 1])
        with l2:
            st.image(logo_path, use_container_width=True)

    st.markdown('<div class="nav-uni-title">UNIVERSITY OF<br>NAROWAL</div>', unsafe_allow_html=True)

    nav_items = [
        ("Dashboard", "🏠  Dashboard"),
        ("Live Camera", "📷  Live Camera"),
        ("Video Detection", "▶️  Video Detection"),
        ("Generate E-Challan", "🧾  Generate E-Challan"),
        ("History", "🕒  History"),
        ("Settings", "⚙️  Settings"),
        ("About", "ℹ️  About"),
    ]

    for page_key, label in nav_items:
        btn_type = "primary" if st.session_state.active_page == page_key else "secondary"
        if st.button(label, type=btn_type, key=f"nav_{page_key}"):
            st.session_state.active_page = page_key
            if page_key not in ["Dashboard", "Live Camera"]:
                st.session_state.cam_running = False
            if page_key != "Video Detection":
                st.session_state.vid_running = False
            st.rerun()

    st.markdown("""
<div class="sidebar-tagline">
Smart City<br>Safer Tomorrow
<div class="sidebar-swoosh"></div>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------
# RIGHT MAIN WORKSPACE
# ------------------------------------------
with main_col:
    # Top Executive Banner (Clean Title: AI E-Challan System)
    st.markdown("""
<div class="top-banner">
<div>
<h1>AI E-Challan System</h1>
<p>Automated Helmet &amp; Phone Violation Detection</p>
</div>
<div>
<span class="status-online-pill"><span class="online-dot"></span> System Online</span>
</div>
</div>
""", unsafe_allow_html=True)

    st.markdown('<div class="ws-container">', unsafe_allow_html=True)

    # ==========================================
    # VIEW 1: DASHBOARD (FULL-WIDTH CAMERA + LOWER HORIZONTAL PROJECT TEAM)
    # ==========================================
    if st.session_state.active_page == "Dashboard":
        with st.container(border=True):
            live_cls = "live-pill active" if st.session_state.cam_running else "live-pill"
            live_label = "🔴 Live Streaming" if st.session_state.cam_running else "● Ready"
            dash_hdr = st.empty()
            dash_hdr.markdown(f"""
<div class="feed-card-header">
<div class="feed-title">📷 Live Camera Feed &nbsp;<span style="font-size:0.82rem; font-weight:700; color:#3B6649;">(Helmet: {st.session_state.helmet_count} &nbsp;|&nbsp; Phone: {st.session_state.phone_count})</span></div>
<span class="{live_cls}">{live_label}</span>
</div>
""", unsafe_allow_html=True)

            dash_cam_slot = st.empty()

            if not st.session_state.cam_running:
                dash_cam_slot.markdown("""
<div style="height:260px; background:linear-gradient(180deg, #3D4E43 0%, #222E27 100%); border-radius:12px; display:flex; flex-direction:column; justify-content:center; align-items:center; color:#FFFFFF; margin-bottom:4px;">
<div style="font-size:2.6rem; opacity:0.9;">📷</div>
<div style="font-weight:700; font-size:1.02rem; margin-top:4px;">Click Start Camera to begin live detection</div>
<div style="font-size:0.80rem; color:#C4D6CA; margin-top:2px;">Or select Video Detection from the left menu to analyze traffic clips</div>
</div>
""", unsafe_allow_html=True)

            b1, b2, b3, b4 = st.columns([1.2, 1.0, 1.0, 1.2], gap="small")
            with b2:
                if st.button("▶ Start Camera", type="primary", key="dash_cam_start"):
                    st.session_state.cam_running = True
                    st.rerun()
            with b3:
                if st.button("⏹ Stop Camera", type="secondary", key="dash_cam_stop"):
                    st.session_state.cam_running = False
                    st.rerun()

        # Lower Linear Horizontal Project Team Strip
        st.markdown("""
<div class="team-row-card">
<div class="team-row-header">
<span>👥 Project Team</span>
<span style="font-size:0.74rem; color:#F2DC9B;">University of Narowal</span>
</div>
<div class="team-row-grid">
<div class="team-tile">
<div class="tile-lbl">🎓 Instructor</div>
<div class="tile-val">Mr. Zeeshan Javed</div>
</div>
<div class="team-tile">
<div class="tile-lbl">👥 Group Members</div>
<div class="tile-sub">• Muhammad Farhan Khalid &nbsp;• Laiyba Tariq<br>• Ayesha Tanveer</div>
</div>
<div class="team-tile">
<div class="tile-lbl">📘 Course &amp; Pipeline</div>
<div class="tile-sub"><strong>Subject:</strong> Programming for AI<br><strong>Status:</strong> Modules 1 &amp; 2 Active</div>
</div>
<div class="team-tile-amber">
<div class="tile-lbl" style="color:#92400E;">⏳ Module 3</div>
<div class="tile-sub" style="color:#7C5B14;">Plate ANPR (24h Hook Ready)</div>
</div>
</div>
</div>
""", unsafe_allow_html=True)

        if st.session_state.cam_running:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                st.error("Webcam not accessible.")
                st.session_state.cam_running = False
            else:
                h_cnt = st.session_state.helmet_count
                p_cnt = st.session_state.phone_count
                frame_idx = 0
                skip_n = int(st.session_state.frame_skip)
                while cap.isOpened() and st.session_state.cam_running:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    frame_idx += 1
                    if frame_idx % skip_n != 0:
                        continue

                    annotated, h_add, p_add = run_fast_inference(frame, st.session_state.conf_slider)
                    h_cnt += h_add
                    p_cnt += p_add
                    st.session_state.helmet_count = h_cnt
                    st.session_state.phone_count = p_cnt

                    disp = resize_keep_aspect(annotated, target_height=274)
                    dash_cam_slot.image(cv2.cvtColor(disp, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=False)
                    dash_hdr.markdown(f"""
<div class="feed-card-header">
<div class="feed-title">📷 Live Camera Feed &nbsp;<span style="font-size:0.82rem; font-weight:700; color:#3B6649;">(Helmet: {h_cnt} &nbsp;|&nbsp; Phone: {p_cnt})</span></div>
<span class="live-pill active">🔴 Live Streaming</span>
</div>
""", unsafe_allow_html=True)
                cap.release()
                save_to_history("Live Webcam", f"Helmet: {h_cnt}, Phone: {p_cnt}")

    # ==========================================
    # VIEW 2: DEDICATED LIVE CAMERA PAGE (LARGE VIEWPORT)
    # ==========================================
    elif st.session_state.active_page == "Live Camera":
        with st.container(border=True):
            c_title, c_s1, c_s2 = st.columns([2.3, 0.95, 0.95], gap="small")
            with c_title:
                st.markdown(f"**📷 High-Speed Live Detection** &nbsp;|&nbsp; Helmet: `{st.session_state.helmet_count}` &nbsp;|&nbsp; Phone: `{st.session_state.phone_count}`")
            with c_s1:
                if st.button("▶ Start Camera", type="primary", key="pg_cam_start"):
                    st.session_state.cam_running = True
                    st.rerun()
            with c_s2:
                if st.button("⏹ Stop Camera", type="secondary", key="pg_cam_stop"):
                    st.session_state.cam_running = False
                    st.rerun()

            cam_box = st.empty()
            if not st.session_state.cam_running:
                cam_box.markdown("""
<div style="height:335px; background:#222E27; border-radius:12px; display:flex; flex-direction:column; justify-content:center; align-items:center; color:#FFFFFF;">
<div style="font-size:2.8rem;">📷</div>
<div style="font-weight:700; font-size:1.02rem; margin-top:6px;">Click Start Camera to begin live webcam monitoring</div>
</div>
""", unsafe_allow_html=True)
            else:
                cap = cv2.VideoCapture(0)
                h_cnt, p_cnt = st.session_state.helmet_count, st.session_state.phone_count
                frame_idx = 0
                skip_n = int(st.session_state.frame_skip)
                while cap.isOpened() and st.session_state.cam_running:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    frame_idx += 1
                    if frame_idx % skip_n != 0:
                        continue
                    annotated, h_add, p_add = run_fast_inference(frame, st.session_state.conf_slider)
                    h_cnt += h_add
                    p_cnt += p_add
                    st.session_state.helmet_count = h_cnt
                    st.session_state.phone_count = p_cnt

                    disp = resize_keep_aspect(annotated, target_height=335)
                    cam_box.image(cv2.cvtColor(disp, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=False)
                cap.release()

    # ==========================================
    # VIEW 3: HIGH-SPEED VIDEO DETECTION PAGE (LARGE VIEWPORT)
    # ==========================================
    elif st.session_state.active_page == "Video Detection":
        with st.container(border=True):
            u1, u2, u3 = st.columns([2.4, 0.95, 0.95], gap="small")
            with u1:
                uploaded_video = st.file_uploader("Upload Traffic Video", type=["mp4", "avi", "mov"], label_visibility="collapsed")
            with u2:
                if st.button("▶ Run Detection", type="primary", key="pg_vid_run"):
                    if uploaded_video is not None:
                        st.session_state.vid_running = True
                        st.rerun()
                    else:
                        st.warning("Upload a video first.")
            with u3:
                if st.button("⏹ Stop Detection", type="secondary", key="pg_vid_stop"):
                    st.session_state.vid_running = False
                    st.rerun()

            v_stat = st.empty()
            v_slot = st.empty()
            if not st.session_state.vid_running:
                v_stat.caption(f"Ready | Detected Counts — Helmet: **{st.session_state.helmet_count}** | Phone: **{st.session_state.phone_count}** | Speed: **{st.session_state.frame_skip}x**")
                v_slot.markdown("""
<div style="height:295px; background:#FBF8EE; border:1.5px dashed #C9A44C; border-radius:12px; display:flex; flex-direction:column; justify-content:center; align-items:center; color:#0E4722;">
<div style="font-size:2.5rem;">🎥</div>
<div style="font-weight:700; font-size:1.0rem; margin-top:4px;">Upload MP4 / AVI / MOV footage above and click Run Detection</div>
<div style="font-size:0.82rem; color:#4A6653;">Full-Size Natural Aspect Ratio + Accelerated 416px Inference</div>
</div>
""", unsafe_allow_html=True)
            else:
                if uploaded_video is not None:
                    temp_vid_path = os.path.join(config.LOCAL_DIR, uploaded_video.name)
                    with open(temp_vid_path, "wb") as f:
                        f.write(uploaded_video.getbuffer())
                    cap = cv2.VideoCapture(temp_vid_path)
                    h_cnt, p_cnt = 0, 0
                    frame_idx = 0
                    skip_n = int(st.session_state.frame_skip)

                    while cap.isOpened() and st.session_state.vid_running:
                        ret, frame = cap.read()
                        if not ret:
                            st.session_state.vid_running = False
                            break
                        frame_idx += 1
                        if frame_idx % skip_n != 0:
                            continue

                        annotated, h_add, p_add = run_fast_inference(frame, st.session_state.conf_slider)
                        h_cnt += h_add
                        p_cnt += p_add
                        st.session_state.helmet_count = h_cnt
                        st.session_state.phone_count = p_cnt

                        disp = resize_keep_aspect(annotated, target_height=295)
                        v_slot.image(cv2.cvtColor(disp, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=False)
                        v_stat.caption(f"🔴 Fast Analyzing (Frame #{frame_idx}) | Helmet: **{h_cnt}** | Phone: **{p_cnt}**")

                    cap.release()
                    st.session_state.vid_running = False
                    if h_cnt > 0 or p_cnt > 0:
                        save_to_history(uploaded_video.name, f"Helmet: {h_cnt}, Phone: {p_cnt}")
                    v_stat.success(f"Completed! Helmet: {h_cnt} | Phone: {p_cnt} — Switch to Generate E-Challan to issue ticket.")

    # ==========================================
    # VIEW 4: GENERATE E-CHALLAN PAGE
    # ==========================================
    elif st.session_state.active_page == "Generate E-Challan":
        fc1, fc2 = st.columns([1.1, 1], gap="medium")
        with fc1:
            with st.container(border=True):
                st.markdown("**🧾 Issue Traffic Violation E-Challan**")
                with st.form("challan_form", border=False):
                    v_type = st.selectbox("Vehicle Category", ["Motorcycle / Bike", "Car / Four-Wheeler"])
                    plate_no = st.text_input("Vehicle Plate (Module 3 ANPR Hook)", value="PENDING-ANPR-24H")
                    n1, n2 = st.columns(2)
                    with n1:
                        h_viol = st.number_input("No-Helmet (PKR 500)", min_value=0, value=int(st.session_state.helmet_count))
                    with n2:
                        p_viol = st.number_input("Phone Use (PKR 1000)", min_value=0, value=int(st.session_state.phone_count))
                    submitted = st.form_submit_button("✅ Issue E-Challan")

                if submitted:
                    if h_viol == 0 and p_viol == 0:
                        st.error("Enter at least 1 violation.")
                    else:
                        total_fine = (h_viol * 500) + (p_viol * 1000)
                        c_id = f"UON-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
                        save_challan(c_id, v_type, plate_no.strip().upper(), h_viol, p_viol, total_fine)
                        save_to_history("E-Challan", f"{c_id} | {plate_no} | PKR {total_fine}")
                        st.session_state.latest_challan = {
                            "id": c_id,
                            "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "vehicle": v_type,
                            "plate": plate_no.strip().upper(),
                            "helmet": h_viol,
                            "phone": p_viol,
                            "fine": total_fine
                        }

        with fc2:
            if st.session_state.latest_challan:
                ch = st.session_state.latest_challan
                st.markdown(f"""
<div class="challan-box">
<div style="display:flex; justify-content:space-between; border-bottom:2px solid #0E4D24; padding-bottom:5px; margin-bottom:6px;">
<strong>UNIVERSITY OF NAROWAL</strong>
<span style="background:#C9A44C; color:#0E4722; padding:1px 8px; border-radius:4px; font-weight:700;">{ch['id']}</span>
</div>
<div><strong>Date:</strong> {ch['time']}</div>
<div><strong>Vehicle:</strong> {ch['vehicle']}</div>
<div><strong>Plate Number:</strong> <code>{ch['plate']}</code></div>
<hr style="border:1px dashed #DFD6BE; margin:6px 0;">
<div>• No-Helmet ({ch['helmet']}x): <strong>PKR {ch['helmet']*500:,}</strong></div>
<div>• Phone Usage ({ch['phone']}x): <strong>PKR {ch['phone']*1000:,}</strong></div>
<hr style="border:1px solid #0E4D24; margin:6px 0;">
<div style="font-size:1.05rem; font-weight:800; text-align:right;">Total Fine: PKR {ch['fine']:,}</div>
</div>
""", unsafe_allow_html=True)
                slip_txt = (
                    f"UNIVERSITY OF NAROWAL - E-CHALLAN\n"
                    f"Challan ID : {ch['id']}\nDate       : {ch['time']}\n"
                    f"Vehicle    : {ch['vehicle']}\nPlate No   : {ch['plate']}\n"
                    f"No-Helmet  : {ch['helmet']} (PKR {ch['helmet']*500})\n"
                    f"Phone Use  : {ch['phone']} (PKR {ch['phone']*1000})\n"
                    f"TOTAL FINE : PKR {ch['fine']}\n"
                )
                st.write("")
                st.download_button("⬇ Download Challan Slip", data=slip_txt, file_name=f"{ch['id']}.txt", mime="text/plain")
            else:
                st.info("Fill the form on the left and click **Issue E-Challan** to generate and download the slip.")

    # ==========================================
    # VIEW 5: HISTORY PAGE
    # ==========================================
    elif st.session_state.active_page == "History":
        h1, h2 = st.columns(2, gap="medium")
        with h1:
            with st.container(border=True):
                st.markdown("**🧾 Issued E-Challans**")
                c_rows = get_challans()
                if c_rows:
                    st.dataframe(
                        pd.DataFrame(c_rows, columns=["ID", "Time", "Vehicle", "Plate", "PKR", "Status"]),
                        height=300, use_container_width=True, hide_index=True
                    )
                else:
                    st.write("No E-Challans issued yet.")
        with h2:
            with st.container(border=True):
                st.markdown("**📋 Detection Logs**")
                h_rows = get_history()
                if h_rows:
                    st.dataframe(
                        pd.DataFrame(h_rows, columns=["Timestamp", "Source", "Details"]),
                        height=300, use_container_width=True, hide_index=True
                    )
                else:
                    st.write("No detection logs yet.")

    # ==========================================
    # VIEW 6: SETTINGS PAGE
    # ==========================================
    elif st.session_state.active_page == "Settings":
        with st.container(border=True):
            st.markdown("**⚙️ AI Model Confidence & Speed Settings**")
            s1, s2 = st.columns(2, gap="large")
            with s1:
                st.session_state.conf_slider = st.slider(
                    "Helmet Detection Confidence Threshold",
                    0.10, 1.00, float(st.session_state.conf_slider), 0.05
                )
            with s2:
                st.session_state.frame_skip = st.slider(
                    "Processing Speed Multiplier (Process Every Nth Frame)",
                    1, 6, int(st.session_state.frame_skip), 1
                )
            st.info(f"Hardware Mode: **{'GPU (FP16 Accelerated)' if USE_HALF else 'CPU (416px Fast Mode)'}** | Phone Confidence: **0.15**")
            if st.button("🔄 Reset Session Violation Counters", type="secondary"):
                st.session_state.helmet_count = 0
                st.session_state.phone_count = 0
                st.success("Counters reset to 0.")

    # ==========================================
    # VIEW 7: ABOUT PAGE
    # ==========================================
    elif st.session_state.active_page == "About":
        with st.container(border=True):
            st.markdown("""
<h3 style="margin-top:0; color:#0E4722;">AI Traffic Violation &amp; E-Challan System</h3>
<p><strong>Subject:</strong> Programming for AI &nbsp;|&nbsp; <strong>Instructor:</strong> Mr. Zeeshan Javed</p>
<p><strong>Group Members:</strong> Muhammad Farhan Khalid, Laiyba Tariq, Ayesha Tanveer</p>
<hr style="border:1px solid #E3DFD3;">
<p><strong>Integrated Pipeline Architecture:</strong></p>
<ul>
<li><strong>Module 1 (Active):</strong> Helmet Detection for Motorcycle Riders</li>
<li><strong>Module 2 (Active):</strong> Mobile Phone Usage Detection</li>
<li><strong>Module 3 (24h Integration Hook):</strong> Automatic Number Plate Recognition (ANPR) for Cars &amp; Bikes</li>
</ul>
""", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)