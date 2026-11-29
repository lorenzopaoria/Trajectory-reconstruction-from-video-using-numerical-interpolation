"""Audit saved results, leakage, numerical errors, clips and the unit test suite."""

from collections import defaultdict
import csv
import math
import os
from pathlib import Path
import platform
import unittest

from .common import read_csv, read_json, sha256_file, write_json
from .course_report import verify_clips
from .publication import collect

ROOT = Path(__file__).resolve().parents[1]


def audit_masks(manifest):
    hidden, visible = defaultdict(set), defaultdict(set)
    for mask in manifest["masks"]:
        key = mask["series_id"]
        h, v = set(mask["hidden_indices"]), set(mask["visible_indices"])
        if h & hidden[key] or h & v:
            raise ValueError("Overlapping hidden observations")
        hidden[key].update(h)
        visible[key].update(v)
    if any(h & visible[k] for k, h in hidden.items()):
        raise ValueError("Hidden observation used as support")
    return sum(map(len, hidden.values()))


def audit_positions(base):
    metrics = {(r["mask_id"], r["method"]): r for r in read_csv(base / "metrics.csv")}
    totals = defaultdict(lambda: [0, 0.0, 0.0])
    with (base / "predictions.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            error = math.hypot(float(row["predicted_x"]) - float(row["reference_x"]),
                               float(row["predicted_y"]) - float(row["reference_y"]))
            if not math.isclose(error, float(row["position_error"]), rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError("Saved Euclidean error is inconsistent")
            total = totals[row["mask_id"], row["method"]]
            total[0] += 1
            total[1] += error
            total[2] += error * error
    for key, (count, total, squared) in totals.items():
        record = metrics[key]
        if (count != int(record["n_valid"]) or not math.isclose(total / count, float(record["ade"]), rel_tol=1e-10, abs_tol=1e-10)
                or not math.isclose(squared, float(record["squared_error_sum"]), rel_tol=1e-10, abs_tol=1e-10)):
            raise ValueError(f"Inconsistent per-gap metrics: {key}")
    return sum(t[0] for t in totals.values())


def main():
    os.chdir(ROOT)
    cached_tools = ROOT / ".cache/tools/bin"
    if cached_tools.is_dir():
        os.environ["PATH"] = str(cached_tools) + os.pathsep + os.environ["PATH"]
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit("Unit tests failed")
    facts, _, _ = collect(ROOT)
    unique = audit_masks(read_json(ROOT / "data/urbantracker/masks/full_video.json"))
    positions = audit_positions(ROOT / "data/urbantracker/results/course")
    if unique != facts["hidden_points"] or positions != facts["predicted_positions"]:
        raise ValueError("Snapshot counts disagree with audited data")
    clips_root = ROOT / "reports/generated/course/clips"
    clips = verify_clips(clips_root, read_json(clips_root / "manifest.json"))
    sources = {str(p.relative_to(ROOT)): sha256_file(p) for folder in ("src", "tests")
               for p in sorted((ROOT / folder).glob("*.py"))}
    sources.update({str(p.relative_to(ROOT)): sha256_file(p)
                    for p in sorted((ROOT / "reports/latex/snippets").glob("*.py"))})
    report = {"status": "ok", "python": platform.python_version(), "tests_run": result.testsRun,
              "tests_skipped": len(result.skipped), "hidden_support_leakage": 0,
              "unique_hidden_points": unique, "audited_predicted_positions": positions,
              "verified_clips": len(clips), "decoded_clip_frames": sum(c["decoded_frames"] for c in clips),
              "source_sha256": sources,
              "scope": "position reconstruction, numerical checks and file integrity"}
    write_json(ROOT / "reports/generated/validation.json", report)
    print(f"Audit complete: {result.testsRun} tests ({len(result.skipped)} skipped), {positions} positions, {len(clips)} clips")


if __name__ == "__main__":
    main()
