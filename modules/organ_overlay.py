
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from modules.torso_mapping import map_torso_point


ORGAN_FILES = {
    "heart": "heart.png",
    "lungs": "lungs_only.png",
    "liver": "liver.png",
}
# ترتيب رسم الأعضاء: الخلفية أولاً ثم الأعضاء الأمامية
DRAW_ORDER = ("lungs", "liver", "heart")


def load_organ_config(config_path: Path) -> dict:
    """تحميل والتحقق من إعدادات مواقع الأعضاء."""

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Organ config not found: {config_path}"
        )

    import json

    config = json.loads(
        config_path.read_text(encoding="utf-8")
    )

    organs = config.get("organs")

    if not isinstance(organs, dict):
        raise ValueError("Invalid organs configuration.")

    for name, item in organs.items():
        for key in ("u", "v", "width_ratio", "height_ratio"):
            if key not in item:
                raise ValueError(
                    f"Missing {key} in organ: {name}"
                )

        u = float(item["u"])
        v = float(item["v"])

        if not (0 <= u <= 1 and 0 <= v <= 1):
            raise ValueError(
                f"Invalid position for organ: {name}"
            )

        if item["width_ratio"] <= 0 or item["height_ratio"] <= 0:
            raise ValueError(
                f"Invalid dimensions for organ: {name}"
            )

    return config


def load_organ_assets(assets_dir: Path) -> dict:
    """تحميل صور PNG مع الحفاظ على قناة Alpha."""

    assets = {}

    for name, filename in ORGAN_FILES.items():

        image_path = assets_dir / filename

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Organ image not found: {image_path}"
            )

        with Image.open(image_path) as image:
            rgba = image.convert("RGBA")
            alpha_range = rgba.getchannel("A").getextrema()

            if alpha_range == (255, 255):
                raise ValueError(
                    f"Image has no transparent pixels: {filename}"
                )

            assets[name] = np.array(rgba).copy()

        print(
            f"Loaded {name}: "
            f"{assets[name].shape[1]}x{assets[name].shape[0]}"
        )

    return assets


def prepare_organ_image(
    image: np.ndarray,
    target_width: int,
    target_height: int,
    rotation_degrees: float = 0.0,
) -> np.ndarray:
    """تغيير حجم العضو مع الحفاظ على نسب الصورة ثم تدويره."""

    source_height, source_width = image.shape[:2]

    target_width = max(1, int(target_width))
    target_height = max(1, int(target_height))

    # الحفاظ على نسبة أبعاد الصورة الأصلية
    scale = min(
        target_width / source_width,
        target_height / source_height,
    )

    new_width = max(1, round(source_width * scale))
    new_height = max(1, round(source_height * scale))

    interpolation = (
        cv2.INTER_AREA if scale < 1
        else cv2.INTER_LINEAR
    )

    resized = cv2.resize(
        image,
        (new_width, new_height),
        interpolation=interpolation,
    )

    # مساحة شفافة بالحجم المستهدف
    canvas = np.zeros(
        (target_height, target_width, 4),
        dtype=np.uint8,
    )

    x = (target_width - new_width) // 2
    y = (target_height - new_height) // 2

    canvas[
        y:y + new_height,
        x:x + new_width
    ] = resized

    if abs(rotation_degrees) < 0.1:
        return canvas

    height, width = canvas.shape[:2]

    center = (
        (width - 1) / 2,
        (height - 1) / 2,
    )

    matrix = cv2.getRotationMatrix2D(
        center,
        rotation_degrees,
        1.0,
    )

    cos_value = abs(matrix[0, 0])
    sin_value = abs(matrix[0, 1])

    rotated_width = max(
        1,
        int(height * sin_value + width * cos_value)
    )

    rotated_height = max(
        1,
        int(height * cos_value + width * sin_value)
    )

    matrix[0, 2] += rotated_width / 2 - center[0]
    matrix[1, 2] += rotated_height / 2 - center[1]

    return cv2.warpAffine(
        canvas,
        matrix,
        (rotated_width, rotated_height),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )


def alpha_blend_center(
    frame: np.ndarray,
    organ_rgba: np.ndarray,
    center: tuple,
) -> None:
    """دمج صورة عضو شفافة فوق إطار OpenCV."""

    organ_height, organ_width = organ_rgba.shape[:2]

    center_x = round(center[0])
    center_y = round(center[1])

    x1 = center_x - organ_width // 2
    y1 = center_y - organ_height // 2

    x2 = x1 + organ_width
    y2 = y1 + organ_height

    frame_height, frame_width = frame.shape[:2]

    # قص الجزء الواقع خارج الصورة
    dst_x1 = max(0, x1)
    dst_y1 = max(0, y1)
    dst_x2 = min(frame_width, x2)
    dst_y2 = min(frame_height, y2)

    if dst_x1 >= dst_x2 or dst_y1 >= dst_y2:
        return

    src_x1 = dst_x1 - x1
    src_y1 = dst_y1 - y1
    src_x2 = src_x1 + (dst_x2 - dst_x1)
    src_y2 = src_y1 + (dst_y2 - dst_y1)

    source = organ_rgba[
        src_y1:src_y2,
        src_x1:src_x2
    ]

    # تحويل RGB إلى BGR ليتوافق مع OpenCV
    foreground = source[:, :, :3][:, :, ::-1].astype(
        np.float32
    )

    alpha = source[:, :, 3:4].astype(
        np.float32
    ) / 255.0

    region = frame[
        dst_y1:dst_y2,
        dst_x1:dst_x2
    ]

    background = region.astype(np.float32)

    blended = (
        foreground * alpha
        + background * (1.0 - alpha)
    )

    region[:] = np.clip(
        blended, 0, 255
    ).astype(np.uint8)


def overlay_organs(
    frame: np.ndarray,
    points: dict,
    geometry: dict,
    organs_config: dict,
    assets: dict,
    smoother=None,
) -> dict:
    """
    تركيب الأعضاء داخل منطقة الجذع،
    مع إمكانية تنعيم المواقع والأحجام والدوران.
    """

    if frame is None or frame.ndim != 3:
        raise ValueError("Invalid camera frame.")

    if geometry is None:
        return {}

    torso_width = geometry["torso_width"]
    torso_height = geometry["torso_height"]
    torso_angle = geometry["torso_angle_deg"]

    rotation = 90.0 - torso_angle

    rendered = {}

    for organ_name in DRAW_ORDER:

        if organ_name not in organs_config:
            continue

        if organ_name not in assets:
            continue

        settings = organs_config[organ_name]

        center = map_torso_point(
            points,
            float(settings["u"]),
            float(settings["v"]),
        )

        if center is None:
            continue

        target_width = max(
            8,
            round(
                torso_width * float(settings["width_ratio"])
            )
        )

        target_height = max(
            8,
            round(
                torso_height * float(settings["height_ratio"])
            )
        )

        organ_rotation = rotation

        # Motion Smoothing
        if smoother is not None:

            smoothed = smoother.smooth(
                organ_name=organ_name,
                center=center,
                width=target_width,
                height=target_height,
                rotation_deg=organ_rotation,
            )

            center = smoothed["center"]
            target_width = smoothed["width"]
            target_height = smoothed["height"]
            organ_rotation = smoothed["rotation"]

        organ_image = prepare_organ_image(
            assets[organ_name],
            target_width,
            target_height,
            organ_rotation,
        )

        alpha_blend_center(
            frame,
            organ_image,
            center,
        )

        rendered[organ_name] = {
            "center": center,
            "width": target_width,
            "height": target_height,
            "rotation": organ_rotation,
        }

    return rendered

    """
    تركيب الأعضاء داخل منطقة الجذع.

    points: نقاط الكتفين والوركين.
    geometry: نتائج calculate_torso_geometry.
    organs_config: إعدادات الأعضاء من JSON.
    assets: صور الأعضاء بصيغة RGBA.

    تعيد مراكز الأعضاء وأحجامها المستخدمة.
    """

    if frame is None or frame.ndim != 3:
        raise ValueError("Invalid camera frame.")

    if geometry is None:
        return {}

    torso_width = geometry["torso_width"]
    torso_height = geometry["torso_height"]
    torso_angle = geometry["torso_angle_deg"]

    # الزاوية اللازمة لمحاذاة العضو مع محور الجذع
    rotation = 90.0 - torso_angle

    rendered = {}

    for organ_name in DRAW_ORDER:

        if organ_name not in organs_config:
            continue

        if organ_name not in assets:
            continue

        settings = organs_config[organ_name]

        center = map_torso_point(
            points,
            float(settings["u"]),
            float(settings["v"]),
        )

        if center is None:
            continue

        target_width = max(
            8,
            round(
                torso_width * float(settings["width_ratio"])
            )
        )

        target_height = max(
            8,
            round(
                torso_height * float(settings["height_ratio"])
            )
        )

        organ_image = prepare_organ_image(
            assets[organ_name],
            target_width,
            target_height,
            rotation,
        )

        alpha_blend_center(
            frame,
            organ_image,
            center,
        )

        rendered[organ_name] = {
            "center": center,
            "width": target_width,
            "height": target_height,
            "rotation": rotation,
        }

    return rendered
