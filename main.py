
from pathlib import Path
import time

import cv2
import mediapipe as mp
import numpy as np

from modules.torso_mapping import calculate_torso_geometry

from modules.organ_overlay import (
    load_organ_config,
    load_organ_assets,
    overlay_organs,
)

from modules.motion_smoothing import OrganMotionSmoother
from modules.landmark_smoothing import LandmarkSmoother


# ============================================================
# 1. PROJECT SETTINGS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent

MODEL_PATH = PROJECT_DIR / "models" / "pose_landmarker_lite.task"
CONFIG_PATH = PROJECT_DIR / "config" / "organ_positions.json"
ASSETS_DIR = PROJECT_DIR / "assets"


# DroidCam settings

CAMERA_INDEX = 1
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480


# Camera orientation

ROTATE_PHONE_FRAME = True
ROTATION_CODE = cv2.ROTATE_90_CLOCKWISE
FLIP_FRAME_HORIZONTALLY = True


# Detection settings

MIN_VISIBILITY = 0.50


# Motion smoothing settings

LANDMARK_ALPHA = 0.45
ORGAN_ALPHA = 0.35


# MediaPipe landmark indexes

LANDMARKS = {
    "Left Shoulder": 11,
    "Right Shoulder": 12,
    "Left Hip": 23,
    "Right Hip": 24,
}


# OpenCV BGR colors

SHOULDER_COLOR = (0, 220, 255)
HIP_COLOR = (0, 255, 80)
TORSO_COLOR = (255, 150, 40)
TEXT_COLOR = (245, 245, 245)


# ============================================================
# 2. CAMERA INITIALIZATION
# ============================================================

def open_camera(camera_index=CAMERA_INDEX):
    """Open DroidCam using Media Foundation."""

    camera = cv2.VideoCapture(
        camera_index,
        cv2.CAP_MSMF
    )

    if not camera.isOpened():

        camera.release()

        print("Media Foundation failed. Trying DirectShow...")

        camera = cv2.VideoCapture(
            camera_index,
            cv2.CAP_DSHOW
        )

    if camera.isOpened():

        camera.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            CAMERA_WIDTH
        )

        camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            CAMERA_HEIGHT
        )

        print(
            f"Camera opened successfully: Index {camera_index}"
        )

    else:

        print(
            f"Could not open DroidCam: Index {camera_index}"
        )

    return camera


# ============================================================
# 3. LANDMARK COORDINATE CONVERSION
# ============================================================

def landmark_to_pixel(
    landmark,
    image_width,
    image_height
):
    """Convert MediaPipe normalized coordinates to pixels."""

    visibility = getattr(
        landmark,
        "visibility",
        1.0
    )

    if (
        visibility is not None
        and visibility < MIN_VISIBILITY
    ):
        return None

    x = int(round(landmark.x * image_width))
    y = int(round(landmark.y * image_height))

    x = max(0, min(image_width - 1, x))
    y = max(0, min(image_height - 1, y))

    return (x, y)


# ============================================================
# 4. BODY LANDMARK SMOOTHING
# ============================================================

def extract_smoothed_points(
    pose_landmarks,
    image_width,
    image_height,
    landmark_smoother
):
    """
    Extract the four torso landmarks
    and apply EMA smoothing.
    """

    raw_points = {}

    for name, landmark_index in LANDMARKS.items():

        landmark = pose_landmarks[landmark_index]

        point = landmark_to_pixel(
            landmark,
            image_width,
            image_height
        )

        raw_points[name] = point

    # Smooth all four landmarks

    smooth_points = landmark_smoother.smooth(
        raw_points
    )

    return smooth_points


# ============================================================
# 5. TORSO DETECTION AND DRAWING
# ============================================================

def extract_and_draw_torso(
    frame,
    pose_landmarks,
    landmark_smoother
):
    """
    Detect shoulders and hips.
    Smooth their positions.
    Draw torso polygon.
    Calculate torso geometry.
    """

    height, width = frame.shape[:2]

    # 1. Extract and smooth landmarks

    points = extract_smoothed_points(
        pose_landmarks,
        width,
        height,
        landmark_smoother
    )

    # 2. Draw detected points

    for name, point in points.items():

        if point is None:
            continue

        color = (
            SHOULDER_COLOR
            if "Shoulder" in name
            else HIP_COLOR
        )

        cv2.circle(
            frame,
            point,
            7,
            color,
            -1
        )

        cv2.circle(
            frame,
            point,
            11,
            (25, 25, 25),
            2
        )

        cv2.putText(
            frame,
            name,
            (
                point[0] + 9,
                point[1] - 9
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            color,
            1,
            cv2.LINE_AA
        )

    # 3. Check all four landmarks

    if any(
        point is None
        for point in points.values()
    ):
        return points, None

    # 4. Create torso polygon

    polygon = np.array(
        [
            points["Left Shoulder"],
            points["Right Shoulder"],
            points["Right Hip"],
            points["Left Hip"],
        ],
        dtype=np.int32
    )

    # 5. Draw transparent torso area

    overlay = frame.copy()

    cv2.fillPoly(
        overlay,
        [polygon],
        TORSO_COLOR
    )

    cv2.addWeighted(
        overlay,
        0.12,
        frame,
        0.88,
        0,
        frame
    )

    cv2.polylines(
        frame,
        [polygon],
        isClosed=True,
        color=TORSO_COLOR,
        thickness=2,
        lineType=cv2.LINE_AA
    )

    # 6. Calculate geometry using smoothed points

    geometry = calculate_torso_geometry(
        points,
        width,
        height
    )

    return points, geometry


# ============================================================
# 6. STATUS DISPLAY
# ============================================================

def draw_status(
    frame,
    text,
    color
):

    cv2.putText(
        frame,
        text,
        (18, 34),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.70,
        color,
        2,
        cv2.LINE_AA
    )


# ============================================================
# 7. TORSO MEASUREMENTS AND FPS
# ============================================================

def draw_metrics(
    frame,
    geometry,
    fps
):

    height = frame.shape[0]

    if geometry is not None:

        metrics = (
            f"Torso W: {geometry['torso_width']:.0f}px  "
            f"H: {geometry['torso_height']:.0f}px  "
            f"Angle: {geometry['torso_angle_deg']:.1f}deg  "
            f"Scale: {geometry['torso_scale']:.3f}"
        )

        cv2.putText(
            frame,
            metrics,
            (18, max(24, height - 44)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.43,
            TEXT_COLOR,
            1,
            cv2.LINE_AA
        )

    cv2.putText(
        frame,
        f"FPS: {fps:.1f}    Press Q to quit",
        (18, height - 15),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        TEXT_COLOR,
        2,
        cv2.LINE_AA
    )


# ============================================================
# 8. MAIN PROGRAM
# ============================================================

def main():

    # --------------------------------------------------------
    # Check model file
    # --------------------------------------------------------

    if not MODEL_PATH.is_file():

        print("Pose model not found:")
        print(MODEL_PATH)

        return

    # --------------------------------------------------------
    # Load organ configuration and images
    # --------------------------------------------------------

    try:

        organ_config = load_organ_config(
            CONFIG_PATH
        )

        organ_assets = load_organ_assets(
            ASSETS_DIR
        )

        print("ORGAN_ASSETS_LOADED_OK")

    except Exception as error:

        print("Could not load organ configuration/assets:")

        print(
            f"{type(error).__name__}: {error}"
        )

        return

    # --------------------------------------------------------
    # Initialize smoothing systems
    # IMPORTANT: Create them outside the video loop
    # --------------------------------------------------------

    landmark_smoother = LandmarkSmoother(
        alpha=LANDMARK_ALPHA
    )

    motion_smoother = OrganMotionSmoother(
        alpha=ORGAN_ALPHA
    )

    print(
        f"Landmark Smoothing: {LANDMARK_ALPHA}"
    )

    print(
        f"Organ Smoothing: {ORGAN_ALPHA}"
    )

    # --------------------------------------------------------
    # Open DroidCam
    # --------------------------------------------------------

    camera = open_camera(CAMERA_INDEX)

    if not camera.isOpened():

        print("Could not open DroidCam.")

        print(
            "Check USB connection and DroidCam Client."
        )

        camera.release()
        return

    print("AnatoLens: Live Anatomy Overlay started.")
    print("Press Q to quit.")

    # --------------------------------------------------------
    # MediaPipe configuration
    # --------------------------------------------------------

    base_options = mp.tasks.BaseOptions(
        model_asset_path=str(MODEL_PATH)
    )

    pose_options = mp.tasks.vision.PoseLandmarkerOptions(

        base_options=base_options,

        running_mode=(
            mp.tasks.vision.RunningMode.VIDEO
        ),

        num_poses=1,

        min_pose_detection_confidence=0.5,

        min_pose_presence_confidence=0.5,

        min_tracking_confidence=0.5
    )

    start_time_ns = time.monotonic_ns()

    last_timestamp_ms = -1

    fps = 0.0

    # ========================================================
    # 9. VIDEO PROCESSING LOOP
    # ========================================================

    try:

        with mp.tasks.vision.PoseLandmarker.create_from_options(
            pose_options
        ) as landmarker:

            while True:

                loop_start = time.perf_counter()

                # --------------------------------------------
                # Read camera frame
                # --------------------------------------------

                success, frame = camera.read()

                if not success or frame is None:

                    print(
                        "No frame received from DroidCam."
                    )

                    landmark_smoother.reset()
                    motion_smoother.reset()

                    break

                # --------------------------------------------
                # Rotate phone image
                # --------------------------------------------

                if ROTATE_PHONE_FRAME:

                    frame = cv2.rotate(
                        frame,
                        ROTATION_CODE
                    )

                # --------------------------------------------
                # Horizontal mirror
                # --------------------------------------------

                if FLIP_FRAME_HORIZONTALLY:

                    frame = cv2.flip(
                        frame,
                        1
                    )

                # --------------------------------------------
                # Convert BGR to RGB
                # --------------------------------------------

                rgb_frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb_frame
                )

                # --------------------------------------------
                # Generate increasing timestamp
                # --------------------------------------------

                timestamp_ms = (
                    time.monotonic_ns()
                    - start_time_ns
                ) // 1_000_000

                timestamp_ms = max(
                    int(timestamp_ms),
                    last_timestamp_ms + 1
                )

                last_timestamp_ms = timestamp_ms

                # --------------------------------------------
                # Detect human pose
                # --------------------------------------------

                result = landmarker.detect_for_video(
                    mp_image,
                    timestamp_ms
                )

                geometry = None

                # =================================================
                # PERSON DETECTED
                # =================================================

                if result.pose_landmarks:

                    points, geometry = extract_and_draw_torso(
                        frame,
                        result.pose_landmarks[0],
                        landmark_smoother
                    )

                    # -----------------------------------------
                    # All four landmarks detected
                    # -----------------------------------------

                    if geometry is not None:

                        # Draw organs with EMA smoothing

                        overlay_organs(
                            frame,
                            points,
                            geometry,
                            organ_config["organs"],
                            organ_assets,
                            smoother=motion_smoother
                        )

                        draw_status(
                            frame,
                            "PERSON DETECTED",
                            (0, 230, 0)
                        )

                    # -----------------------------------------
                    # Incomplete torso landmarks
                    # -----------------------------------------

                    else:

                        motion_smoother.reset()

                        draw_status(
                            frame,
                            "PERSON DETECTED - SHOW SHOULDERS AND HIPS",
                            (0, 190, 255)
                        )

                # =================================================
                # NO PERSON DETECTED
                # =================================================

                else:

                    landmark_smoother.reset()
                    motion_smoother.reset()

                    draw_status(
                        frame,
                        "NO PERSON DETECTED - FACE THE CAMERA",
                        (0, 80, 255)
                    )

                # --------------------------------------------
                # Calculate FPS
                # --------------------------------------------

                elapsed = max(
                    time.perf_counter() - loop_start,
                    1e-6
                )

                current_fps = 1.0 / elapsed

                if fps == 0.0:

                    fps = current_fps

                else:

                    fps = (
                        0.90 * fps
                        + 0.10 * current_fps
                    )

                # --------------------------------------------
                # Display measurements
                # --------------------------------------------

                draw_metrics(
                    frame,
                    geometry,
                    fps
                )

                # --------------------------------------------
                # Display final frame
                # --------------------------------------------

                cv2.imshow(
                    "AnatoLens - Live Anatomy Overlay",
                    frame
                )

                # --------------------------------------------
                # Quit with Q
                # --------------------------------------------

                if (
                    cv2.waitKey(1) & 0xFF
                ) == ord("q"):

                    break

    except Exception as error:

        print(
            "An error occurred while initializing "
            "MediaPipe or processing video:"
        )

        print(
            f"{type(error).__name__}: {error}"
        )

        print(
            "Send the complete error text "
            "before changing any library."
        )

    finally:

        camera.release()

        cv2.destroyAllWindows()

        landmark_smoother.reset()
        motion_smoother.reset()

        print("AnatoLens: Camera closed.")


# ============================================================
# 10. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()
