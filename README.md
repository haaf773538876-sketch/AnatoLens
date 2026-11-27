# AnatoLens
### AI-Based Human Anatomy Visualization and Learning System

**Version:** `v0.1 – Working Prototype`  
**Status:** Active development  
**Platform tested:** Windows 10 Pro (64-bit)  
**Python tested:** 3.14.7

AnatoLens is an educational proof of concept that uses a regular camera, MediaPipe Pose Landmarker, and OpenCV to detect a person's torso and place illustrative 2D anatomy assets over the torso region.

> **Important scope note:** AnatoLens does not see, scan, or detect real internal organs. The heart, lungs, and liver shown by the prototype are illustrative digital images placed at approximate locations using visible body landmarks. The current system is a 2D educational visualization prototype, not a medical device, diagnostic tool, or anatomical measurement system.

---

## Current prototype capabilities

- Capture a live camera stream through OpenCV.
- Use MediaPipe Pose Landmarker to detect body landmarks.
- Extract the left/right shoulders and hips.
- Estimate the torso quadrilateral and calculate:
  - shoulder center and hip center;
  - torso center;
  - shoulder width and hip width;
  - average torso width and torso height;
  - torso angle and normalized torso scale.
- Map normalized positions inside the torso to image coordinates using bilinear interpolation.
- Overlay transparent PNG illustrations for the heart, lungs, and liver.
- Smooth landmark and organ positions using Exponential Moving Average (EMA).
- Display detection status and approximate processing FPS.

The prototype has been exercised with an Android phone camera connected to a Windows computer through DroidCam USB. The camera index and orientation are configurable in `main.py`.

## Technology stack

| Technology | Role |
|---|---|
| Python | Main programming language |
| MediaPipe Tasks – Pose Landmarker | Human pose landmark detection |
| OpenCV | Camera capture, image processing, drawing, and alpha compositing |
| NumPy | Coordinate and image array operations |
| Pillow | PNG image loading and alpha-channel handling |
| JSON | Initial normalized organ-position configuration |

## Processing pipeline

```text
Camera stream
    ↓
OpenCV frame capture and orientation correction
    ↓
MediaPipe Pose Landmarker
    ↓
Shoulder and hip landmark extraction
    ↓
Landmark EMA smoothing
    ↓
Torso geometry calculation
    ↓
Normalized torso-coordinate mapping
    ↓
Organ placement and resizing
    ↓
Organ EMA smoothing
    ↓
Transparent image compositing
    ↓
Live educational visualization
```

## Repository layout

```text
AnatoLens/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── models/
│   └── README.md
│       # Instructions for downloading the model; the .task file is not committed
│
├── assets/
│   ├── heart.png
│   ├── lungs_only.png
│   └── liver.png
│
├── modules/
│   ├── __init__.py
│   ├── torso_mapping.py
│   ├── organ_overlay.py
│   ├── motion_smoothing.py
│   └── landmark_smoothing.py
│
├── config/
│   └── organ_positions.json
│
└── tests/
    ├── test_organ_overlay.py
    ├── test_motion_smoothing.py
    └── test_landmark_smoothing.py
```

The `tests/` directory above is the recommended published layout. If the test scripts are currently in the project root, move them into `tests/` before committing, or adjust the commands below to match their actual locations.

## Requirements

The following versions match the working environment reported for the current prototype. They are pinned for reproducibility of this setup; they are not a guarantee that every operating system or Python version will work with the same combination.

- Python 3.14.7 (tested)
- `mediapipe==1.2.3`
- `opencv-contrib-python==5.1.0.95`
- `numpy==2.5.5`
- `Pillow==13.0.0`

Do not install `opencv-python` alongside `opencv-contrib-python` in the same environment. Both provide the `cv2` module.

## Setup on Windows

### 1. Clone the repository

After creating the GitHub repository, replace `<YOUR_GITHUB_USERNAME>` with your GitHub username:

```powershell
git clone https://github.com/<YOUR_GITHUB_USERNAME>/AnatoLens.git
cd AnatoLens
```

### 2. Create a virtual environment

```powershell
py -3.14 -m venv .venv
```

Activate it in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1
```

If script activation is blocked, you can use the environment's Python executable directly:

```powershell
& ".\.venv\Scripts\python.exe" --version
```

### 3. Install Python dependencies

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

### 4. Download the Pose Landmarker model

Create the model directory:

```powershell
New-Item -ItemType Directory -Path ".\models" -Force
```

Download the Lite model from the Google-hosted MediaPipe model location:

```powershell
$url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"

Invoke-WebRequest -Uri $url -OutFile ".\models\pose_landmarker_lite.task"
```

The expected local path is:

```text
models/pose_landmarker_lite.task
```

The model file is intentionally excluded from this repository by `.gitignore`; download it separately using the official model URL above. Review the upstream model and package terms before redistributing the model file.

### 5. Prepare the camera

The current local setup uses an Android phone connected to Windows through DroidCam USB. Keep the DroidCam desktop client open before starting AnatoLens.

The current `main.py` defaults to camera index `1` and uses Media Foundation first, with DirectShow as a fallback. If your camera index or orientation differs, adjust the camera settings near the top of `main.py`.

### 6. Run AnatoLens

```powershell
& ".\.venv\Scripts\python.exe" ".\main.py"
```

Press `Q` in the video window to close the application.

## Running the tests

The project has small standalone checks for torso mapping, overlay rendering, and smoothing. If the scripts are stored in `tests/`, run:

```powershell
& ".\.venv\Scripts\python.exe" ".\tests\test_motion_smoothing.py"
& ".\.venv\Scripts\python.exe" ".\tests\test_landmark_smoothing.py"
& ".\.venv\Scripts\python.exe" ".\tests\test_organ_overlay.py"
```

The tests use local project files and illustrative assets. They do not establish medical accuracy.

## Current limitations

- Organ placement is approximate and based on a 2D torso quadrilateral inferred from shoulder and hip landmarks.
- The system does not infer internal anatomy, depth, body composition, or patient-specific organ positions.
- The current assets and normalized positions require further anatomical review and calibration.
- The current image overlay is not a 3D reconstruction and does not provide occlusion or depth-aware rendering.
- Tracking quality depends on camera framing, lighting, visibility of shoulders and hips, camera orientation, and distance from the camera.
- The prototype has not been clinically validated and must not be used for diagnosis or medical decisions.
- Interactive organ selection, Arabic educational panels, and Android deployment are planned future work, not completed features.

## Roadmap

- [x] Live camera capture on the tested Windows setup
- [x] Pose landmark detection
- [x] Torso geometry and normalized coordinate mapping
- [x] Initial heart, lungs, and liver overlay
- [x] Initial EMA smoothing for landmarks and organ overlays
- [ ] Improve anatomical placement calibration
- [ ] Add organ selection and visibility controls
- [ ] Add Arabic educational information for each organ
- [ ] Improve tracking robustness and performance
- [ ] Evaluate a 3D visualization approach
- [ ] Explore an Android implementation

## Asset and model references

See [`ASSET_SOURCES.md`](ASSET_SOURCES.md) for image attribution and the external model link.

## Project license

A source-code license has not yet been selected for this project. Do not assume that the project code, third-party images, and external model all share the same license. Add a `LICENSE` file only after the project team has agreed on the appropriate license and reviewed the asset terms.

## العربية

**AnatoLens** نموذج أولي تعليمي يستخدم كاميرا عادية لاكتشاف وضعية الجسم وتحديد منطقة الجذع، ثم يعرض رسومات تشريحية افتراضية للقلب والرئتين والكبد في مواضع تقريبية مرتبطة بنقاط الكتفين والوركين.

الكاميرا العادية لا ترى الأعضاء الحقيقية داخل الجسم. ما يظهر على الشاشة هو تركيب بصري ثنائي الأبعاد لصور تعليمية، وليس تصويراً طبياً أو تشخيصاً أو قياساً تشريحياً دقيقاً.

### ما تم إنجازه في النسخة الأولية

- تشغيل بث الكاميرا عبر OpenCV.
- اكتشاف نقاط الجسم باستخدام MediaPipe Pose Landmarker.
- تحديد الكتفين والوركين ورسم منطقة الجذع.
- حساب مركز الجذع وعرضه وارتفاعه وزاويته ومقياسه النسبي.
- تحويل الإحداثيات النسبية داخل الجذع إلى إحداثيات الصورة.
- تركيب صور القلب والرئتين والكبد مع قناة الشفافية.
- إضافة تنعيم أولي لحركة نقاط الجسم والأعضاء باستخدام EMA.

### ما لم يكتمل بعد

- المعايرة التشريحية الدقيقة لمواضع الأعضاء.
- التفاعل بالضغط على العضو وعرض معلوماته بالعربية.
- العرض ثلاثي الأبعاد.
- تطبيق Android.
- التحقق السريري أو الطبي؛ فهذا ليس هدف النسخة الحالية.

AnatoLens مشروع تعليمي وتقني قيد التطوير، والهدف من النسخة `v0.1` هو إثبات إمكانية تنفيذ الفكرة الأساسية بصرياً ثم تحسينها تدريجياً.
