
import math
from typing import Optional


def calculate_torso_geometry(
    points: dict,
    image_width: int,
    image_height: int
) -> Optional[dict]:
    """
    حساب الخصائص الهندسية لمنطقة الجذع.

    المدخلات:
        points: إحداثيات الكتفين والوركين بالبكسل.
        image_width: عرض الصورة.
        image_height: ارتفاع الصورة.

    المخرجات:
        مركز الجذع، العرض، الارتفاع، الزاوية والمقياس.
    """

    required_points = [
        "Left Shoulder",
        "Right Shoulder",
        "Left Hip",
        "Right Hip"
    ]

    # التحقق من وجود النقاط الأربع
    for name in required_points:
        if name not in points or points[name] is None:
            return None

    if image_width <= 0 or image_height <= 0:
        raise ValueError("Image dimensions must be positive.")

    left_shoulder = points["Left Shoulder"]
    right_shoulder = points["Right Shoulder"]
    left_hip = points["Left Hip"]
    right_hip = points["Right Hip"]

    # 1. حساب منتصف الكتفين
    shoulder_center = (
        (left_shoulder[0] + right_shoulder[0]) / 2,
        (left_shoulder[1] + right_shoulder[1]) / 2
    )

    # 2. حساب منتصف الوركين
    hip_center = (
        (left_hip[0] + right_hip[0]) / 2,
        (left_hip[1] + right_hip[1]) / 2
    )

    # 3. حساب عرض الكتفين
    shoulder_width = math.dist(
        left_shoulder,
        right_shoulder
    )

    # 4. حساب عرض الوركين
    hip_width = math.dist(
        left_hip,
        right_hip
    )

    # 5. متوسط عرض الجذع
    torso_width = (
        shoulder_width + hip_width
    ) / 2

    # 6. حساب ارتفاع الجذع
    torso_height = math.dist(
        shoulder_center,
        hip_center
    )

    # 7. حساب مركز الجذع
    torso_center = (
        (shoulder_center[0] + hip_center[0]) / 2,
        (shoulder_center[1] + hip_center[1]) / 2
    )

    # 8. حساب زاوية الجذع
    dx = hip_center[0] - shoulder_center[0]
    dy = hip_center[1] - shoulder_center[1]

    torso_angle = math.degrees(
        math.atan2(dy, dx)
    )

    # 9. حساب المقياس النسبي للجذع
    torso_scale = torso_height / image_height

    return {
        "shoulder_center": shoulder_center,
        "hip_center": hip_center,
        "torso_center": torso_center,
        "shoulder_width": shoulder_width,
        "hip_width": hip_width,
        "torso_width": torso_width,
        "torso_height": torso_height,
        "torso_angle_deg": torso_angle,
        "torso_scale": torso_scale
    }

def map_torso_point(points: dict, u: float, v: float):
    """
    تحويل إحداثيات نسبية داخل الجذع إلى إحداثيات بكسل.

    u: الموقع الأفقي من 0 إلى 1.
    v: الموقع الرأسي من 0 إلى 1.

    (0, 0) = Left Shoulder
    (1, 0) = Right Shoulder
    (1, 1) = Right Hip
    (0, 1) = Left Hip
    """

    required = [
        "Left Shoulder",
        "Right Shoulder",
        "Right Hip",
        "Left Hip"
    ]

    for name in required:
        if name not in points or points[name] is None:
            return None

    if not 0 <= u <= 1 or not 0 <= v <= 1:
        raise ValueError("u and v must be between 0 and 1")

    ls = points["Left Shoulder"]
    rs = points["Right Shoulder"]
    rh = points["Right Hip"]
    lh = points["Left Hip"]

    # Bilinear Interpolation
    x = (
        (1-u)*(1-v)*ls[0]
        + u*(1-v)*rs[0]
        + u*v*rh[0]
        + (1-u)*v*lh[0]
    )

    y = (
        (1-u)*(1-v)*ls[1]
        + u*(1-v)*rs[1]
        + u*v*rh[1]
        + (1-u)*v*lh[1]
    )

    return (round(x, 2), round(y, 2))

