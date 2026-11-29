"""Self-contained road-plane geometry: normalized DLT, WGS84 and projection.

Coordinates in the local plane are always [East, North] in metres. Image
coordinates stored in calibration documents are normalized by frame size.
The implementation uses NumPy linear algebra and SciPy's convex hull only.
"""

from itertools import combinations
from math import comb
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull, QhullError

from .common import read_json, sha256_file

SCHEMA = "trajectory.road-plane"


class ProjectionError(ValueError):
    """A point cannot be mapped inside the calibrated road domain."""


def points(values, minimum=1):
    array = np.asarray(values, dtype=float)
    if array.ndim != 2 or array.shape[1] != 2 or len(array) < minimum or not np.isfinite(array).all():
        raise ValueError(f"Expected at least {minimum} finite two-dimensional points")
    return array


def geographic(values):
    array = points(values)
    if np.any(np.abs(array[:, 0]) > 90) or np.any(np.abs(array[:, 1]) > 180):
        raise ValueError("Latitude/longitude outside WGS84 ranges")
    return array


def metres_per_radian(origin):
    latitude = geographic([origin])[0, 0]
    phi = np.deg2rad(latitude)
    a, flattening = 6378137.0, 1 / 298.257223563
    e2 = flattening * (2 - flattening)
    factor = 1 - e2 * np.sin(phi) ** 2
    east = a * np.cos(phi) / np.sqrt(factor)
    north = a * (1 - e2) / factor ** 1.5
    if abs(east) < 1e-6:
        raise ValueError("Local geographic coordinates are undefined at the poles")
    return np.array([east, north])


def local_to_wgs84(east_north, origin):
    """First-order local WGS84 chart; not a global geodesic transformation."""
    local = points(east_north)
    delta = np.rad2deg(local / metres_per_radian(origin))
    world = np.asarray(origin, dtype=float) + delta[:, [1, 0]]
    world[:, 1] = (world[:, 1] + 180) % 360 - 180
    return geographic(world)


def wgs84_to_local(latitude_longitude, origin):
    world = geographic(latitude_longitude)
    geographic([origin])
    delta = world - np.asarray(origin, dtype=float)
    delta[:, 1] = (delta[:, 1] + 180) % 360 - 180
    return np.deg2rad(delta[:, [1, 0]]) * metres_per_radian(origin)


def transform(matrix, coordinates):
    xy = points(coordinates)
    homogeneous = np.column_stack((xy, np.ones(len(xy)))) @ np.asarray(matrix, dtype=float).T
    if not np.isfinite(homogeneous).all() or np.any(np.abs(homogeneous[:, 2]) < 1e-12):
        raise ProjectionError("Homogeneous denominator is zero or nonfinite")
    return homogeneous[:, :2] / homogeneous[:, 2, None]


def normalized_dlt(image, ground):
    """Solve Ah=0 with full SVD, including the 8-by-9 four-point case."""
    image, ground = points(image, 4), points(ground, 4)
    if image.shape != ground.shape:
        raise ValueError("Image and ground correspondences must be aligned")

    def normalize(array):
        center = array.mean(axis=0)
        distance = np.linalg.norm(array - center, axis=1).mean()
        if distance <= np.finfo(float).eps:
            raise ValueError("Coincident calibration points")
        scale = np.sqrt(2) / distance
        matrix = np.array([[scale, 0, -scale * center[0]], [0, scale, -scale * center[1]], [0, 0, 1]])
        return transform(matrix, array), matrix

    source, source_scale = normalize(image)
    target, target_scale = normalize(ground)
    x, y = source.T
    e, n = target.T
    zero, one = np.zeros(len(x)), np.ones(len(x))
    system = np.empty((2 * len(x), 9))
    system[::2] = np.column_stack((x, y, one, zero, zero, zero, -e * x, -e * y, -e))
    system[1::2] = np.column_stack((zero, zero, zero, x, y, one, -n * x, -n * y, -n))
    if np.linalg.matrix_rank(system) < 8:
        raise ValueError("Degenerate correspondences: DLT needs rank at least eight")
    _, _, right = np.linalg.svd(system, full_matrices=True)
    matrix = np.linalg.solve(target_scale, right[-1].reshape(3, 3) @ source_scale)
    matrix /= np.linalg.norm(matrix)
    if np.linalg.matrix_rank(matrix) != 3:
        raise ValueError("Singular fitted homography")
    return matrix


def fit_plane(image, ground, threshold=1.0):
    """Deterministic four-point consensus followed by an all-inlier DLT fit."""
    image, ground = points(image, 4), points(ground, 4)
    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError("Inlier threshold must be positive and finite")
    if len(image) != len(ground):
        raise ValueError("Mismatched calibration point counts")
    if comb(len(image), 4) > 512:
        rng = np.random.default_rng(0)
        sampled = set()
        while len(sampled) < 512:
            sampled.add(tuple(sorted(rng.choice(len(image), 4, replace=False).tolist())))
        candidates = sorted(sampled)
    else:
        candidates = combinations(range(len(image)), 4)
    best = None
    for sample in candidates:
        indices = np.asarray(sample)
        try:
            matrix = normalized_dlt(image[indices], ground[indices])
            residuals = np.linalg.norm(transform(matrix, image) - ground, axis=1)
        except (ValueError, np.linalg.LinAlgError):
            continue
        inliers = residuals <= threshold
        score = (int(inliers.sum()), -float(np.sum(residuals[inliers] ** 2)))
        if inliers.sum() >= 4 and (best is None or score > best[0]):
            best = score, inliers
    if best is None:
        raise ValueError("No nondegenerate consensus of four calibration points")
    inliers = best[1]
    matrix = normalized_dlt(image[inliers], ground[inliers])
    residuals = np.linalg.norm(transform(matrix, image) - ground, axis=1)
    return matrix, inliers, residuals


def source_identity(source):
    path = Path(source).expanduser().resolve()
    # Real files are content-bound, so a relocated copy remains identifiable.
    if path.is_file():
        return {"kind": "sha256", "value": sha256_file(path)}
    # Useful for explicitly synthetic fixtures; this does not validate a real video.
    return {"kind": "synthetic-path", "value": str(path)}


def create_document(image_pixels, world_points, width, height, *, camera_id, source, threshold=1.0):
    image, world = points(image_pixels, 4), geographic(world_points)
    if width <= 0 or height <= 0 or not camera_id:
        raise ValueError("Positive frame dimensions and a camera identity are required")
    image = image / np.array([width, height])
    if np.any(image < 0) or np.any(image > 1):
        raise ValueError("Calibration image points must lie inside the frame")
    # Circular averaging avoids an origin on the wrong side of the date line.
    radians = np.deg2rad(world[:, 1])
    origin = [float(world[:, 0].mean()), float(np.rad2deg(np.arctan2(np.sin(radians).mean(), np.cos(radians).mean())))]
    ground = wgs84_to_local(world, origin)
    matrix, inliers, residuals = fit_plane(image, ground, threshold)
    selected = image[inliers]
    hull = ConvexHull(selected)
    document = {"schema": SCHEMA, "schema_version": 1, "status": "ready", "camera_id": camera_id,
                "frame_width": int(width), "frame_height": int(height), "coords_normalized": True,
                "image_points": image.tolist(), "world_points": world.tolist(), "homography": matrix.tolist(),
                "local_origin": {"latitude": origin[0], "longitude": origin[1], "axis_order": ["east", "north"], "units": "m"},
                "inlier_mask": inliers.tolist(), "residuals_m": residuals.tolist(),
                "rms_m": float(np.sqrt(np.mean(residuals[inliers] ** 2))), "inlier_threshold_m": float(threshold),
                "valid_image_polygon": selected[hull.vertices].tolist(), "source": source_identity(source), "preprocessing": {}}
    RoadPlane(document)
    return document


class RoadPlane:
    """Validated project-native calibration; no external backend or GUI."""

    def __init__(self, document):
        self.document = document
        if document.get("schema") != SCHEMA or document.get("schema_version") != 1 or document.get("status") != "ready":
            raise ValueError("A ready trajectory.road-plane calibration is required")
        self.size = np.array([document["frame_width"], document["frame_height"]], dtype=float)
        if not np.isfinite(self.size).all() or np.any(self.size <= 0) or np.any(self.size != np.floor(self.size)):
            raise ValueError("Frame dimensions must be positive integers")
        if document.get("coords_normalized") is not True or not document.get("camera_id"):
            raise ValueError("Normalized image coordinates and camera identity are required")
        self.matrix = np.asarray(document["homography"], dtype=float)
        if self.matrix.shape != (3, 3) or not np.isfinite(self.matrix).all() or np.linalg.matrix_rank(self.matrix) != 3:
            raise ValueError("Homography must be a finite nonsingular 3-by-3 matrix")
        origin = document["local_origin"]
        if origin.get("axis_order") != ["east", "north"] or origin.get("units") != "m":
            raise ValueError("The local coordinate convention must be East/North in metres")
        self.origin = (origin["latitude"], origin["longitude"])
        metres_per_radian(self.origin)
        self.polygon = points(document["valid_image_polygon"], 3)
        if np.any(self.polygon < 0) or np.any(self.polygon > 1):
            raise ValueError("Road polygon must be inside the normalized image")
        try:
            hull = ConvexHull(self.polygon)
        except QhullError as error:
            raise ValueError("Road polygon is degenerate") from error
        if len(hull.vertices) != len(self.polygon):
            raise ValueError("Road polygon must be convex with distinct vertices")
        edges = np.roll(self.polygon, -1, axis=0) - self.polygon
        turns = edges[:, 0] * np.roll(edges[:, 1], -1) - edges[:, 1] * np.roll(edges[:, 0], -1)
        if not (np.all(turns > 0) or np.all(turns < 0)):
            raise ValueError("Road polygon vertices must be cyclically ordered")
        self.edges = edges
        image, world = points(document["image_points"], 4), geographic(document["world_points"])
        inliers = np.asarray(document["inlier_mask"])
        if len(image) != len(world) or inliers.shape != (len(image),) or inliers.dtype != bool or inliers.sum() < 4:
            raise ValueError("Aligned calibration points and at least four declared inliers are required")
        if np.any(image < 0) or np.any(image > 1):
            raise ValueError("Image control points must be normalized")
        residuals = np.linalg.norm(transform(self.matrix, image) - wgs84_to_local(world, self.origin), axis=1)
        rms = float(np.sqrt(np.mean(residuals[inliers] ** 2)))
        if not np.isfinite(document["rms_m"]) or not np.isclose(rms, document["rms_m"], atol=1e-6, rtol=1e-6):
            raise ValueError("Stored fit residual does not match the homography and control points")

    @classmethod
    def load(cls, path):
        return cls(read_json(path))

    def validate_source(self, width, height, source, preprocessing=None):
        size = np.asarray([width, height], dtype=float)
        if not np.isfinite(size).all() or np.any(size <= 0) or not np.isclose(size[0] / size[1], self.size[0] / self.size[1], rtol=1e-9):
            raise ValueError("Calibration and source aspect ratios differ")
        if self.document.get("preprocessing", {}) != (preprocessing or {}):
            raise ValueError("Calibration and source preprocessing differ")
        if source_identity(source) != self.document["source"]:
            raise ValueError("Calibration belongs to a different source")

    def project(self, pixel, width, height):
        value = np.asarray(pixel, dtype=float)
        if value.shape != (2,) or not np.isfinite(value).all():
            raise ProjectionError("Pixel must be a finite two-dimensional point")
        normalized = value / np.array([width, height])
        displacement = normalized - self.polygon
        cross = self.edges[:, 0] * displacement[:, 1] - self.edges[:, 1] * displacement[:, 0]
        if not (np.all(cross >= -1e-12) or np.all(cross <= 1e-12)):
            raise ProjectionError("Point is outside the valid road polygon")
        east_north = transform(self.matrix, [normalized])
        world = local_to_wgs84(east_north, self.origin)[0]
        return {"east_m": float(east_north[0, 0]), "north_m": float(east_north[0, 1]),
                "latitude_deg": float(world[0]), "longitude_deg": float(world[1])}
