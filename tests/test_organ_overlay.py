
from pathlib import Path

import cv2
import numpy as np

from modules.torso_mapping import calculate_torso_geometry
from modules.organ_overlay import (
    load_organ_config,
    load_organ_assets,
    overlay_organs,
)


PROJECT_DIR = Path(__file__).resolve().parent

config = load_organ_config(
    PROJECT_DIR / "config" / "organ_positions.json"
)

assets = load_organ_assets(
    PROJECT_DIR / "assets"
)

# إنشاء صورة اختبار بخلفية رمادية
frame = np.full(
    (480, 640, 3),
    (230, 230, 230),
    dtype=np.uint8,
)

# نقاط جذع افتراضية للاختبار
points = {
    "Left Shoulder": (210, 100),
    "Right Shoulder": (430, 100),
    "Right Hip": (390, 360),
    "Left Hip": (250, 360),
}

# حساب هندسة الجذع
geometry = calculate_torso_geometry(
    points,
    frame.shape[1],
    frame.shape[0],
)

# رسم منطقة الجذع للاختبار
polygon = np.array(
    [
        points["Left Shoulder"],
        points["Right Shoulder"],
        points["Right Hip"],
        points["Left Hip"],
    ],
    dtype=np.int32,
)

cv2.fillPoly(frame, [polygon], (180, 180, 180))

# تركيب الأعضاء
rendered = overlay_organs(
    frame,
    points,
    geometry,
    config["organs"],
    assets,
)

output_path = PROJECT_DIR / "overlay_test.png"

if not cv2.imwrite(str(output_path), frame):
    raise RuntimeError("Could not save overlay_test.png")

print("OVERLAY_TEST_OK")
print("Saved:", output_path)
print("Rendered organs:", list(rendered.keys()))

for name, data in rendered.items():
    print(name, data)
