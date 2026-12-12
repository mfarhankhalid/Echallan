# Echallan

Automated traffic violation detection: helmet compliance and phone-use detection from images and videos with a unified Streamlit interface.

## Repository Structure


echallan/
├── README.md
├── requirements.txt
├── shared/
│   └── config.py                    # Paths, thresholds, and output directories
├── helmet_detection/
│   ├── detect.py                    # Helmet detection & tracking logic
│   └── models/                      # Place helmet-11s.pt here (git-ignored)
├── phone_detection/
│   ├── detect.py                    # Phone detection & tracking logic
│   └── models/                      # Place phone_best.pt here (git-ignored)
├── ui/
│   └── app.py                       # Streamlit UI dashboard
├── data/
│   ├── samples/                     # Committed test images/videos
│   └── local/                       # User uploads (git-ignored)
└── outputs/                         # Annotated results (git-ignored)
```

## Model Files (Not in Repo)
Due to size limits, `.pt` models are not committed. You must download and place them:
- **Helmet Model:** `helmet_detection/models/helmet-11s.pt` (109 MB) → *[Add Download Link]*
- **Phone Model:** `phone_detection/models/phone_best.pt` (18 MB) → *[Add Download Link]*

## Setup & Installation
1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Ensure you have the Microsoft Visual C++ Redistributable installed (required for PyTorch on Windows).

## How to Run
Launch the Streamlit UI from the root directory:
```bash
python -m streamlit run ui/app.py
```

## Features
- **Helmet & Phone Detection:** Runs YOLO inference on uploaded images or videos.
- **Tracking & Filtering:** Uses ByteTrack to require violations to persist for 5+ frames, dramatically reducing false positives.
- **Dynamic UI:** Adjustable confidence slider and persistent detection history using SQLite.
```