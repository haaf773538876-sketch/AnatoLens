
class LandmarkSmoother:
    """
    Smooth MediaPipe body landmark coordinates
    using Exponential Moving Average (EMA).
    """

    def __init__(self, alpha=0.45):

        if not 0 < alpha <= 1:
            raise ValueError(
                "Alpha must be greater than 0 and <= 1"
            )

        self.alpha = alpha
        self.states = {}

    def reset(self):
        """Clear all previous landmark positions."""
        self.states.clear()

    def smooth(self, points):
        """
        Smooth the coordinates of detected landmarks.

        Input:
            {
                "Left Shoulder": (x, y),
                "Right Shoulder": (x, y),
                "Left Hip": (x, y),
                "Right Hip": (x, y)
            }

        Returns:
            A dictionary containing smoothed coordinates.
        """

        if not isinstance(points, dict):
            raise TypeError("points must be a dictionary")

        # If any required point is missing,
        # clear previous positions to avoid stale tracking.
        if not points or any(
            point is None for point in points.values()
        ):
            self.reset()
            return dict(points)

        smoothed_points = {}

        for name, point in points.items():

            if len(point) != 2:
                raise ValueError(
                    f"Invalid coordinates for {name}"
                )

            current_x = float(point[0])
            current_y = float(point[1])

            previous = self.states.get(name)

            # First detection: use current coordinates
            if previous is None:

                smooth_x = current_x
                smooth_y = current_y

            else:

                previous_x, previous_y = previous

                smooth_x = (
                    self.alpha * current_x
                    + (1 - self.alpha) * previous_x
                )

                smooth_y = (
                    self.alpha * current_y
                    + (1 - self.alpha) * previous_y
                )

            # Store values for next frame
            self.states[name] = (
                smooth_x,
                smooth_y
            )

            smoothed_points[name] = (
                int(round(smooth_x)),
                int(round(smooth_y))
            )

        return smoothed_points
