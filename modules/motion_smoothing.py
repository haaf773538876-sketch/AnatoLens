
import math


class OrganMotionSmoother:
    """
    Exponential Moving Average (EMA)
    لتنعيم حركة الأعضاء الافتراضية.
    """

    def __init__(self, alpha=0.35):

        if not 0 < alpha <= 1:
            raise ValueError(
                "Alpha must be greater than 0 and <= 1"
            )

        self.alpha = alpha
        self.states = {}

    def reset(self, organ_name=None):
        """إعادة ضبط حالة عضو واحد أو جميع الأعضاء."""

        if organ_name is None:
            self.states.clear()
        else:
            self.states.pop(organ_name, None)

    def smooth(
        self,
        organ_name,
        center,
        width,
        height,
        rotation_deg
    ):
        """
        تنعيم:
        - مركز العضو
        - العرض
        - الارتفاع
        - زاوية الدوران
        """

        current = {
            "center_x": float(center[0]),
            "center_y": float(center[1]),
            "width": float(width),
            "height": float(height),
            "rotation": float(rotation_deg),
        }

        # أول إطار: اعتماد القيم كما هي
        if organ_name not in self.states:

            self.states[organ_name] = current.copy()

            return {
                "center": (
                    current["center_x"],
                    current["center_y"]
                ),
                "width": max(1, round(current["width"])),
                "height": max(1, round(current["height"])),
                "rotation": current["rotation"],
            }

        previous = self.states[organ_name]

        a = self.alpha

        # تنعيم الموقع والحجم
        for key in (
            "center_x",
            "center_y",
            "width",
            "height"
        ):

            previous[key] = (
                a * current[key]
                + (1 - a) * previous[key]
            )

        # تنعيم الزاوية مع مراعاة عبور حدود 180 درجة
        angle_difference = (
            (current["rotation"] - previous["rotation"] + 180)
            % 360
        ) - 180

        previous["rotation"] = (
            previous["rotation"]
            + a * angle_difference
        )

        # حصر الزاوية
        previous["rotation"] = (
            (previous["rotation"] + 180) % 360
        ) - 180

        return {
            "center": (
                previous["center_x"],
                previous["center_y"]
            ),
            "width": max(1, round(previous["width"])),
            "height": max(1, round(previous["height"])),
            "rotation": previous["rotation"],
        }
