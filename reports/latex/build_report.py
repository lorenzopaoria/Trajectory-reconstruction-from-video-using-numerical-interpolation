"""Prepare the report figures, compile locally, and package portable LaTeX sources."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
ASSETS = {
    "course_comparison.png": "reports/generated/course/course_comparison.png",
    "chebyshev_runge.png": "reports/generated/course/experiments/chebyshev_runge.png",
    "clip_rene.jpg": None,
    "calibration_coverage.png": "reports/generated/ground/calibration_coverage.png",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", help="Path to tectonic or pdflatex")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--clip-preview", type=Path, help="Preview from a newly generated passage clip")
    parser.add_argument("--output-directory", type=Path, help="Build separately, preserving the published report")
    args = parser.parse_args()
    output = args.output_directory.resolve() if args.output_directory else HERE
    output.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(PROJECT))
    from src.publication import generate
    generate(output / "generated")
    if output != HERE:
        for name in ("relazione_progetto.tex", "README.md"):
            shutil.copy2(HERE / name, output / name)
        shutil.copytree(HERE / "snippets", output / "snippets", dirs_exist_ok=True)
    figures = output / "figures"
    figures.mkdir(exist_ok=True)
    provenance = []
    for name, relative in ASSETS.items():
        if name == "clip_rene.jpg":
            clips = json.loads((PROJECT / "reports/generated/course/clips/manifest.json").read_text())
            preview = next(c for c in clips if c["video_id"] == "urban_rene")
            source = (args.clip_preview.resolve() if args.clip_preview else
                      PROJECT / "reports/generated/course/clips" / (preview["clip_id"] + ".jpg"))
        else:
            source = PROJECT / relative
        if not source.is_file():
            raise FileNotFoundError(f"Missing report figure: {source}")
        target = figures / name
        shutil.copy2(source, target)
        provenance.append({"file": "figures/" + name, "source": str(source.relative_to(PROJECT)) if source.is_relative_to(PROJECT) else str(source),
                           "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
    (output / "figure_sources.json").write_text(json.dumps(provenance, indent=2) + "\n")
    if not args.prepare_only:
        cached_engine = PROJECT / ".cache" / "tools" / "tectonic-0.17.0" / "tectonic"
        engine = (args.engine or shutil.which("tectonic") or shutil.which("pdflatex")
                  or (str(cached_engine) if cached_engine.is_file() else None))
        if not engine:
            parser.error("Install tectonic/pdflatex or specify --engine; figures have been prepared.")
        source = "relazione_progetto.tex"
        if engine and Path(engine).is_file():
            engine = str(Path(engine).resolve())
        environment = dict(os.environ)
        environment.setdefault("XDG_CACHE_HOME", str(PROJECT / ".cache"))
        if "tectonic" in Path(engine).name:
            subprocess.run([engine, "--keep-logs", source], cwd=output, env=environment, check=True)
        else:
            for _ in range(3):
                subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", source], cwd=output, check=True)
        root_pdf = output / "relazione_progetto.pdf" if args.output_directory else PROJECT / "relazione_progetto.pdf"
        if not args.output_directory:
            shutil.copy2(output / "relazione_progetto.pdf", root_pdf)
    archive = output / "relazione_progetto_sorgenti.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for name in ("relazione_progetto.tex", "README.md", "figure_sources.json"):
            bundle.write(output / name, name)
        for name in ASSETS:
            bundle.write(figures / name, "figures/" + name)
        for name in ("numbers.tex", "results.tex", "experiments.tex", "metric_results.tex", "conclusions.tex", "snapshot.json"):
            bundle.write(output / "generated" / name, "generated/" + name)
        for path in sorted((output / "snippets").glob("*")):
            if path.suffix in (".py", ".md"):
                bundle.write(path, "snippets/" + path.name)
    print(f"LaTeX: {output / 'relazione_progetto.tex'}")
    print(f"Sources: {archive}")
    if not args.prepare_only:
        print(f"PDF: {root_pdf}")


if __name__ == "__main__":
    main()
