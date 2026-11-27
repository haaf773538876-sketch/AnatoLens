# Models

Download the MediaPipe Pose Landmarker Lite model into this directory:

`pose_landmarker_lite.task`

PowerShell:

```powershell
$url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task"
Invoke-WebRequest -Uri $url -OutFile ".\models\pose_landmarker_lite.task"
```

The `.task` file is excluded from Git by the root `.gitignore`. See the official documentation:
https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker
