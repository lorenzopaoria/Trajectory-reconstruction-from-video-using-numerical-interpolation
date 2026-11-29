"""Compile the personal study guide, separate from the professor's report."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine")
    args = parser.parse_args()
    sys.path.insert(0, str(PROJECT))
    from src.publication import generate
    generate(PROJECT / "reports/latex/generated")
    engine = (args.engine or shutil.which("tectonic") or shutil.which("pdflatex")
              or str(PROJECT / ".cache/tools/tectonic-0.17.0/tectonic"))
    if not Path(engine).is_file() and not shutil.which(engine):
        parser.error("Install Tectonic or pdfLaTeX, or use --engine")
    environment = dict(os.environ)
    environment.setdefault("XDG_CACHE_HOME", str(PROJECT / ".cache"))
    if "tectonic" in Path(engine).name:
        subprocess.run([engine, "--keep-logs", "studio.tex"], cwd=HERE, env=environment, check=True)
    else:
        for _ in range(3):
            subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", "studio.tex"], cwd=HERE, check=True)
    shutil.copy2(HERE / "studio.pdf", PROJECT / "studio.pdf")
    print(f"Study guide: {PROJECT / 'studio.pdf'}")


if __name__ == "__main__":
    main()
