
from modules.landmark_smoothing import LandmarkSmoother


smoother = LandmarkSmoother(alpha=0.45)

# First frame
points_1 = {
    "Left Shoulder": (200, 100),
    "Right Shoulder": (300, 100),
    "Left Hip": (220, 300),
    "Right Hip": (280, 300),
}

result_1 = smoother.smooth(points_1)

print("FRAME 1:")
print(result_1)


# Second frame: all points move 20 pixels
points_2 = {
    "Left Shoulder": (220, 120),
    "Right Shoulder": (320, 120),
    "Left Hip": (240, 320),
    "Right Hip": (300, 320),
}

result_2 = smoother.smooth(points_2)

print("\nFRAME 2:")
print(result_2)


# Verify EMA calculation
assert result_2["Left Shoulder"] == (209, 109)

assert result_2["Right Shoulder"] == (309, 109)

assert result_2["Left Hip"] == (229, 309)

assert result_2["Right Hip"] == (289, 309)

print("\nLANDMARK_SMOOTHING_TEST_OK")


# Test missing landmark handling
incomplete_points = {
    "Left Shoulder": (230, 130),
    "Right Shoulder": None,
    "Left Hip": (250, 330),
    "Right Hip": (310, 330),
}

result_3 = smoother.smooth(incomplete_points)

assert result_3["Right Shoulder"] is None

assert len(smoother.states) == 0

print("MISSING_LANDMARK_RESET_OK")
