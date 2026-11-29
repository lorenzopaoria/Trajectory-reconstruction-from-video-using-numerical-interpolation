"""Project-native road calibration and explicit East/North coordinates."""

from pathlib import Path

from . import calibration
from .common import read_json, sha256_file

PROJECT = Path(__file__).resolve().parents[1]


def project_path(value):
    path = Path(value).expanduser()
    return path.resolve() if path.is_absolute() else (PROJECT / path).resolve()


def settings(path="configs/georeferencing.json"):
    config = read_json(project_path(path))
    config["calibration_directory"] = str(project_path(config["calibration_directory"]))
    return config


class GroundCalibration:
    def __init__(self, config, video_id, width, height):
        scene = config["scenes"][video_id]
        self.path = Path(config["calibration_directory"]) / (scene["camera_id"] + ".json")
        if not self.path.is_file():
            raise FileNotFoundError(f"Missing road calibration: {self.path}")
        self.calibration_sha256 = sha256_file(self.path)
        self.projector = calibration.RoadPlane.load(self.path)
        if sha256_file(self.path) != self.calibration_sha256:
            raise ValueError("Calibration changed while loading")
        self.document = self.projector.document
        if self.document["camera_id"] != scene["camera_id"]:
            raise ValueError("Calibration camera identity differs from the configured scene")
        self.width, self.height = int(width), int(height)
        self.source = str(project_path(scene["source"]))
        self.projector.validate_source(self.width, self.height, self.source)

    def project(self, pixel):
        return self.projector.project(pixel, self.width, self.height)

    def world_coordinates(self, east_north):
        return calibration.local_to_wgs84(east_north, self.projector.origin)

    def local_coordinates(self, latitude_longitude):
        return calibration.wgs84_to_local(latitude_longitude, self.projector.origin)


def calibration_status(config, data_root=None):
    root = project_path(data_root or "data/urbantracker")
    records = []
    for video, scene in config["scenes"].items():
        path = Path(config["calibration_directory"]) / (scene["camera_id"] + ".json")
        record = {"video_id": video, "camera_id": scene["camera_id"], "path": str(path), "status": "missing"}
        if path.exists():
            try:
                metadata = read_json(root / "prepared" / video / "metadata.json")
                model = GroundCalibration(config, video, metadata["width"], metadata["height"])
                record.update(status="ready", control_points=len(model.document["image_points"]), fit_rms_m=model.document["rms_m"])
            except (ValueError, OSError, KeyError) as error:
                record.update(status="invalid", message=str(error))
        records.append(record)
    return records
