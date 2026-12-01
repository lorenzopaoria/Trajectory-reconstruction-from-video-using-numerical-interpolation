"""Inspect road-plane calibrations or fit a calibration from measured JSON points."""

import argparse
import json
from pathlib import Path

from .calibration import create_document
from .common import read_json, write_json
from .georeference import calibration_status, project_path, settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/georeferencing.json")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--scene", help="Configured scene identity")
    parser.add_argument("--points", type=Path, help="JSON containing image_points_px and world_points_lat_lon")
    parser.add_argument("--threshold", type=float, default=1.0, help="Inlier threshold in metres")
    parser.add_argument("--overwrite", action="store_true", help="Explicitly replace an existing fitted calibration")
    args = parser.parse_args()
    config = settings(args.config)
    if args.status:
        print(json.dumps(calibration_status(config), indent=2, ensure_ascii=False))
        return
    if args.scene not in config["scenes"] or args.points is None:
        parser.error("Use --status, or provide --scene and --points with measured correspondences")
    scene = config["scenes"][args.scene]
    output = Path(config["calibration_directory"]) / (scene["camera_id"] + ".json")
    if output.exists() and not args.overwrite:
        parser.error(f"Calibration already exists: {output}; use --overwrite only for a deliberate new fit")
    source = project_path(scene["source"])
    if not source.is_file():
        parser.error(f"Raw video required for a new calibration: {source}")
    metadata = read_json(project_path("data/urbantracker/prepared") / args.scene / "metadata.json")
    measured = read_json(args.points)
    document = create_document(measured["image_points_px"], measured["world_points_lat_lon"],
                               metadata["width"], metadata["height"], camera_id=scene["camera_id"],
                               source=str(source), threshold=args.threshold)
    write_json(output, document)
    print(f"Saved {output}: {sum(document['inlier_mask'])} inliers; RMS {document['rms_m']:.6g} m")


if __name__ == "__main__":
    main()
