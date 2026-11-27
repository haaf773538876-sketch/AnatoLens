
from modules.motion_smoothing import OrganMotionSmoother


smoother = OrganMotionSmoother(alpha=0.35)

# الإطار الأول
first = smoother.smooth(
    "heart",
    center=(100, 200),
    width=100,
    height=150,
    rotation_deg=0
)

print("FRAME 1:", first)


# الإطار الثاني: تغير واضح في موقع وحجم العضو
second = smoother.smooth(
    "heart",
    center=(120, 220),
    width=120,
    height=170,
    rotation_deg=10
)

print("FRAME 2:", second)


# التحقق من القيم المتوقعة
assert second["center"] == (107.0, 207.0)
assert second["width"] == 107
assert second["height"] == 157
assert abs(second["rotation"] - 3.5) < 1e-9

print("MOTION_SMOOTHING_TEST_OK")


# اختبار إعادة الضبط
smoother.reset("heart")

third = smoother.smooth(
    "heart",
    center=(300, 300),
    width=80,
    height=100,
    rotation_deg=20
)

assert third["center"] == (300.0, 300.0)

print("RESET_TEST_OK")
