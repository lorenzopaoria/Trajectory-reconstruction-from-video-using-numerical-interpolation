"""Reproduce numerical results from bundled observations; no GPU, video or GUI."""

import argparse
import math
from pathlib import Path
import subprocess
import sys

from .common import read_csv, write_json

ROOT = Path(__file__).resolve().parents[1]


def compare(expected, actual, keys, fields):
    def indexed(path):
        return {tuple(r[k] for k in keys): r for r in read_csv(path)}
    left, right = indexed(expected), indexed(actual)
    if left.keys() != right.keys():
        raise ValueError(f"Different result cases: {actual}")
    for key in left:
        for field in fields:
            a, b = left[key][field], right[key][field]
            if a == b:
                continue
            if not a or not b or not math.isclose(float(a), float(b), rel_tol=1e-8, abs_tol=1e-9):
                raise ValueError(f"Numerical mismatch: {key}, {field}: {a} != {b}")
    return len(left)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/reproduced"))
    parser.add_argument("--skip-experiments", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()

    def run(module, *options):
        subprocess.run([sys.executable, "-B", "-m", module, *map(str, options)], cwd=ROOT, check=True)

    run("src.benchmark", "--output", output / "pixel")
    run("src.metric_benchmark", "--saved-projections", "--output", output / "ground")
    if not args.skip_experiments:
        run("src.course_experiments", "--results", output / "pixel", "--output", output / "experiments")
    base = ROOT / "data/urbantracker/results"
    checked = {}
    for name in ("course", "ground"):
        actual = output / ("pixel" if name == "course" else "ground") / "summary.csv"
        checked[name] = compare(base / name / "summary.csv", actual,
                                ("kind", "method", "gap_size"),
                                ("micro_ade", "micro_rms_position", "n_masks", "n_valid", "failed_masks"))
    write_json(output / "verification.json", {"status": "ok", "checked_summary_rows": checked,
               "relative_tolerance": 1e-8, "absolute_tolerance": 1e-9,
               "scope": "interpolated positions compared with the saved pixel and metric references"})
    print(f"Numerical reproduction verified: {checked}; {output}")


if __name__ == "__main__":
    main()
