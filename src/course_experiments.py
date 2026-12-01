"""Study the effect of visible-support size on the saved video gaps."""

import argparse
import copy
from pathlib import Path

from .benchmark import aggregate, evaluate, load_series
from .common import read_csv, read_json, sha256_file, write_csv, write_json


def support_experiment(data_root, config, mask_path, results, output):
    manifest = read_json(mask_path)
    series, sources, _ = load_series(data_root, config)
    if sources != manifest["source_sha256"]:
        raise ValueError("Source data changed since masks were created")
    combined = []
    for per_side in (2, 3):
        derived = copy.deepcopy(manifest)
        for mask in derived["masks"]:
            visible = mask["visible_indices"]
            split = len(visible) // 2
            mask["visible_indices"] = visible[split - per_side:split] + visible[split:split + per_side]
            frames = mask["visible_frames"]
            mask["visible_frames"] = frames[split - per_side:split] + frames[split:split + per_side]
        derived["support_study"] = {"source_mask_sha256": sha256_file(mask_path), "nodes_per_side": per_side,
                                    "policy": "nearest visible nodes, same hidden observations"}
        write_json(output / f"masks_support_{2 * per_side}.json", derived)
        metrics, predictions = evaluate(series, derived, config["methods"])
        del predictions
        summary = aggregate(metrics)
        del metrics
        combined.extend(dict(row, support_nodes=2 * per_side) for row in summary)
    combined.extend(dict(row, support_nodes=8) for row in read_csv(results / "summary.csv"))
    write_csv(output / "support_study.csv", combined)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path("data/urbantracker"))
    parser.add_argument("--config", type=Path, default=Path("configs/course_static.json"))
    parser.add_argument("--mask-file", type=Path, default=Path("data/urbantracker/masks/full_video.json"))
    parser.add_argument("--results", type=Path, default=Path("data/urbantracker/results/course"))
    parser.add_argument("--output", type=Path, default=Path("reports/generated/course/experiments"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    support_experiment(args.data_root, read_json(args.config), args.mask_file, args.results, args.output)
    write_json(args.output / "experiment_notes.json", {
        "support": "4/6/8 visible nodes, same hidden samples; exact polynomial degree at most 3/5/7",
        "metrics": "Position errors in video pixels; timings are descriptive single-fit measurements",
    })
    print(f"Course experiments saved: {args.output}")


if __name__ == "__main__":
    main()
