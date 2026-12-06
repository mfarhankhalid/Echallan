# Echallan

Automated traffic violation detection: helmet compliance and phone-use detection from
images,videos with a unified interface for reviewing results and saving annotated evidence
images for e-challan review.

---

## Table of Contents

- [Overview](#overview)
- [Team and Ownership](#team-and-ownership)
- [Repository Structure](#repository-structure)
- [Requirements](#requirements)
- [Setup](#setup)
- [Model Files](#model-files)
- [Running the Project](#running-the-project)
- [Detection Output Format](#detection-output-format)
- [Configuration](#configuration)
- [Scope and Limitations](#scope-and-limitations)
- [Contributing](#contributing)


---

## Overview

Echallan is a modular computer-vision system that flags two common traffic violations:

| Violation | Module | Description |
|---|---|---|
| Helmet non-compliance | `helmet_detection/` | Detects riders without a helmet |
| Phone use while driving | `phone_detection/` | Detects a phone in a rider's hand |

Both detectors expose an identical `detect_*()` function that returns a standardised
list of detections, so the UI can consume either module without knowing its internals.
Annotated evidence images are written to `outputs/`.

---

## Team and Ownership

| Member | Role | Owns |
|---|---|---|
| **Muhammad Farhan Khalid** | Helmet Detection | `helmet_detection/`: model inference, `detect_helmet()` |
| **Laiyba Tariq** | Phone Detection | `phone_detection/`: model inference, `detect_phone()` |
| **Ayesha Tanveer** | User Interface | `ui/app.py`: interface, file upload, result rendering |
| **All three** | Shared | `shared/config.py` (paths and thresholds) and `data/` (test media) |

`outputs/` is generated at runtime and is never committed.

> **Rule of ownership:** each member commits only to their own module. Changes to
> `shared/config.py` are discussed before merging, since all three modules depend on it.

---

## Repository Structure

```
echallan/
│
├── README.md
├── .gitignore
├── requirements.txt
│
├── shared/
│   ├── __init__.py
│   └── config.py                    # Model paths, confidence/IoU thresholds, output dir
│
├── helmet_detection/
│   ├── __init__.py
│   ├── detect.py                    # detect_helmet() -> list of detections
│   └── models/
│       └── best.pt                  # Pretrained helmet model (git-ignored)
│
├── phone_detection/
│   ├── __init__.py
│   ├── detect.py                    # detect_phone() -> list of detections
│   └── models/
│       └── phone_best.pt            # Pretrained phone model (git-ignored)
│
├── ui/
│   ├── __init__.py
│   └── app.py                       # Unified UI entry point
│
├── data/
│   ├── samples/                     # Small committed test files
│   │   ├── rider.jpg
│   │   └── test_video.mp4
│   └── local/                       # Large local test media (git-ignored)
│       └── .gitkeep
│
└── outputs/                         # Annotated results (git-ignored)
    └── .gitkeep
```

---

## Requirements

- **Python 3.11 or 3.12** recommended. Newer Python versions may not yet be supported by
  PyTorch and Ultralytics, so check their release notes before upgrading.
- **Windows / macOS / Linux**
- **Microsoft Visual C++ Redistributable (x64)** on Windows, required by PyTorch.
  Download: https://aka.ms/vs/17/release/vc_redist.x64.exe
- **Hardware:** a CPU is enough to run the detectors. A CUDA-capable GPU makes inference
  faster. <!-- TODO: confirm CPU/GPU behaviour on your machines -->

All Python dependencies are listed in [`requirements.txt`](requirements.txt).

---

## Setup

### 1. Clone the repository

```bash
git clone <https://github.com/mfarhankhalid/Echallan.git>   # TODO: replace with the real repository URL
cd echallan
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the model files

Model weights are **not stored in git** because they are large binary files. Download
both files from the links in [Model Files](#model-files), place them at the listed
paths, and verify their checksums.

### 5. Smoke test

```bash
python -c "from helmet_detection.detect import detect_helmet; print('import OK')"
python -c "from phone_detection.detect import detect_phone; print('import OK')"
```

If both print `import OK`, the environment is ready.

---

## Model Files

The `.pt` weight files are **git-ignored** to keep the repository lightweight. Place
each file at the path shown below.

| File and destination | Owner | Size | SHA-256 | Download |
|---|---|---|---|---|
| `helmet_detection/models/best.pt` | Muhammad Farhan Khalid | TODO | TODO | TODO: add link |
| `phone_detection/models/phone_best.pt` | Laiyba Tariq | TODO | TODO | TODO: add link |

**Verify a download** and compare the output with the SHA-256 value in the table:

```powershell
# Windows (PowerShell)
certutil -hashfile helmet_detection\models\best.pt SHA256
```

```bash
# macOS
shasum -a 256 helmet_detection/models/best.pt

# Linux
sha256sum helmet_detection/models/best.pt
```

If a model file is missing, the corresponding `detect_*()` call raises a
`FileNotFoundError` with the expected path. The paths are defined in
[`shared/config.py`](shared/config.py).

---

## Running the Project

### Helmet detection (standalone)

```python
from helmet_detection.detect import detect_helmet

results = detect_helmet("data/samples/rider.jpg", conf=0.4)
for d in results:
    print(d["label"], d["conf"], d["box"])
```

### Phone detection (standalone)

```python
from phone_detection.detect import detect_phone

results = detect_phone("data/samples/rider.jpg", conf=0.4)
for d in results:
    print(d["label"], d["conf"], d["box"])
```

### Unified interface

```bash
python -m ui.app
```

> **TODO (Ayesha Tanveer):** name the UI framework and confirm the exact launch command
> here. For example, a Streamlit app is started with `streamlit run ui/app.py` instead.

Annotated results are saved to `outputs/`.

---

## Detection Output Format

Every `detect_*()` function returns a **list of dictionaries** with this schema:

```python
{
    "label": "no_helmet",   # class name as produced by the model
    "conf":  0.87,          # confidence, 0.0 – 1.0
    "box":   [x1, y1, x2, y2]  # bounding box in pixels
}
```

The UI consumes this schema directly. It does **not** import Ultralytics or PyTorch.
If a module changes its return format, the UI owner must be notified before merging.

### Class labels

| Module | Labels the model can return |
|---|---|
| Helmet detection | `no_helmet`, TODO: list the rest |
| Phone detection | TODO: list the labels |

Annotated images are written to `outputs/` and are safe to delete at any time.

---

## Configuration

Model paths, confidence and IoU thresholds, and the output directory are all defined in
[`shared/config.py`](shared/config.py). The `conf` argument passed to `detect_*()`
overrides the default confidence threshold for a single call.

---

## Scope and Limitations

- **Input:** the examples and tested workflow use still images. <!-- TODO: state whether
  video input is supported and how to run it; data/samples/test_video.mp4 is included -->
- **Output:** the system produces annotated evidence images. It does not file or submit
  challans.
- **Accuracy:** detection quality depends on lighting, camera angle, distance, occlusion
  and image resolution. Detections can be wrong, so treat them as candidates for human
  review rather than final proof of a violation.
- **Privacy:** images and annotated outputs may show faces and number plates. Store and
  share them only as your organisation's policy and local law allow, and never commit
  them to the repository.

---

## Contributing

This is a three-person group project. To keep the repository stable:

1. **Do not push directly to `main`.**
2. Create a branch per feature:
   ```bash
   git checkout -b feat/helmet-inference      # Muhammad Farhan
   git checkout -b feat/phone-inference       # Laiyba Tariq
   git checkout -b feat/ui-dashboard          # Ayesha Tanveer
   ```
3. Commit to your own module only. Do not edit another member's folder.
4. Changes to `shared/config.py` or the detection output format require agreement
   from all three members.
5. Open a Pull Request into `main` and tag a reviewer.

### What not to commit

- `.pt` model weights (see [Model Files](#model-files))
- Anything under `data/local/` or `outputs/`, except the `.gitkeep` placeholders
- Virtual environments (`.venv/`, `venv/`)
- `__pycache__/`, IDE folders, OS clutter

Your `.gitignore` should contain these rules so the folders stay in the repository while
their contents do not:

```gitignore
*.pt
.venv/
venv/
__pycache__/

data/local/*
!data/local/.gitkeep

outputs/*
!outputs/.gitkeep
```

---

