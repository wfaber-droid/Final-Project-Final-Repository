"""
ND Robotic Football: Bézier Curve Path Smoothing Module
Converts discrete grid waypoints into smooth, continuous kinematic trajectories.
"""

import numpy as np

def quadratic_bezier(p0, p1, p2, num_samples=25):
    """
    Generates smooth coordinates along a quadratic Bézier curve segment.
    p0: Segment start point (x, y) or (col, row)
    p1: Control point / corner apex (x, y)
    p2: Segment end point (x, y)
    """
    t = np.linspace(0, 1, num_samples)[:, np.newaxis]
    p0, p1, p2 = np.array(p0, dtype=float), np.array(p1, dtype=float), np.array(p2, dtype=float)
    curve = (1 - t)**2 * p0 + 2 * (1 - t) * t * p1 + t**2 * p2
    return curve


def extract_waypoints(path):
    """
    Filters discrete grid path to extract key corner inflection waypoints.
    """
    if not path or len(path) <= 2:
        return path

    waypoints = [path[0]]
    for i in range(1, len(path) - 1):
        prev_p = np.array(path[i - 1])
        curr_p = np.array(path[i])
        next_p = np.array(path[i + 1])

        dir1 = curr_p - prev_p
        dir2 = next_p - curr_p

        if not np.array_equal(dir1, dir2):
            waypoints.append(path[i])

    waypoints.append(path[-1])
    return waypoints


def generate_bezier_trajectory(path, samples_per_segment=20):
    """
    Converts a discrete grid path list of (row, col) into a smooth continuous trajectory.
    Returns an (N, 2) array of (row, col) coordinates along the smoothed curve.
    """
    waypoints = extract_waypoints(path)
    if len(waypoints) <= 2:
        return np.array(path, dtype=float)

    curve_segments = []
    n_w = len(waypoints)

    for i in range(n_w - 1):
        w_curr = waypoints[i]
        w_next = waypoints[i + 1]

        # Determine segment control points
        if i == 0:
            p0 = np.array(w_curr, dtype=float)
        else:
            p0 = 0.5 * (np.array(waypoints[i - 1]) + np.array(w_curr))

        p1 = np.array(w_curr if i > 0 else 0.5 * (np.array(w_curr) + np.array(w_next)), dtype=float)

        if i == n_w - 2:
            p2 = np.array(w_next, dtype=float)
        else:
            p2 = 0.5 * (np.array(w_curr) + np.array(w_next))

        seg = quadratic_bezier(p0, p1, p2, num_samples=samples_per_segment)
        curve_segments.append(seg)

    return np.vstack(curve_segments)
