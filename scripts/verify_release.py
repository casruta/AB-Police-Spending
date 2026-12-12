"""Verify a release in a temporary project copy without modifying versioned files.

The default run uses the included clean inputs. --from-source also rebuilds
them from the exact source vintage. --notebooks adds execution of all three
notebooks and implies --from-source because the first notebook cleans the data.
"""
from __future__ import annotations

import argparse
import csv
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageFilter, ImageStat

from validate_deliverables import FIGURES, figure_files

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ["clean_crime.py", "clean_spending.py", "clean_context.py", "clean_peer.py",
         "clean_province_spending.py", "clean_province_contract.py"]
NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z")


def run(directory, script, *args):
    print(f"$ python scripts/{script} {' '.join(args)}".rstrip(), flush=True)
    subprocess.run([sys.executable, str(directory / "scripts" / script), *args], cwd=directory,
                   check=True, env={**os.environ, "MPLBACKEND": "Agg", "PYTHONDONTWRITEBYTECODE": "1"})


def agree(before, after):
    if before == after:
        return True
    if not NUMBER.fullmatch(before) or not NUMBER.fullmatch(after):
        return False
    # Require exact equality for integers. Machine precision may differ across
    # BLAS builds for fitted coefficients, t intervals and tiny residuals.
    if re.fullmatch(r"[+-]?\d+", before) and re.fullmatch(r"[+-]?\d+", after):
        return int(before) == int(after)
    return math.isclose(float(before), float(after), rel_tol=1e-9, abs_tol=1e-9)


def numerical_files(root):
    return {f.relative_to(root) for target in ("data/clean", "output/tables")
            for f in (root / target).glob("*.csv")}


def compare_csvs(published, built):
    original, new = numerical_files(published), numerical_files(built)
    if original != new:
        raise ValueError(f"CSV inventory changed: {sorted(original ^ new)}")
    for path in sorted(original):
        with (published / path).open(encoding="utf-8-sig", newline="") as a, \
             (built / path).open(encoding="utf-8-sig", newline="") as b:
            before, after = list(csv.reader(a)), list(csv.reader(b))
        if len(before) != len(after):
            raise ValueError(f"{path} changed row count from {len(before)} to {len(after)}")
        for i, (row, other) in enumerate(zip(before, after), 1):
            if len(row) != len(other):
                raise ValueError(f"{path} row {i} changed shape")
            for j, (x, y) in enumerate(zip(row, other)):
                if not agree(x, y):
                    raise ValueError(f"{path} row {i}, column {before[0][j]}: published {x!r}, rebuilt {y!r}")
    return len(original)


def compare_charts(published, built):
    # Compare coarse image structure to catch stale charts. Anti-aliasing and
    # PNG encoding can vary across renderers. The exact plotted coordinates
    # are checked separately in the numerical CSVs.
    for figure, _ in FIGURES:
        for folder in ("figures", "figures/print"):
            path = Path(folder) / figure
            with Image.open(published / path) as a, Image.open(built / path) as b:
                if a.size != b.size:
                    raise ValueError(f"Regenerated figure changed size: {path}")
                def smooth(im):
                    return im.convert("RGB").resize((320, round(320 * im.height / im.width)),
                                                    Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(1))
                diff = ImageStat.Stat(ImageChops.difference(smooth(a), smooth(b)))
                if max(diff.rms) > 4.5:
                    raise ValueError(f"Regenerated chart layout or marks differ: {path} (RGB RMS {diff.rms})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-source", action="store_true",
                        help="also check the pinned source extracts, run the cleaners and replicate the headline estimates")
    parser.add_argument("--notebooks", action="store_true",
                        help="execute the three notebooks in new kernels, including source cleaning")
    args = parser.parse_args()
    full = args.from_source or args.notebooks

    print("Checking the files as published.", flush=True)
    run(ROOT, "validate_deliverables.py")
    run(ROOT, "report_tables.py", "--check")
    run(ROOT, "budget_and_crime.py")
    with tempfile.TemporaryDirectory(prefix="edmonton-report-") as temp:
        built = Path(temp) / "study"
        shutil.copytree(ROOT, built, ignore=shutil.ignore_patterns(
            ".git", ".venv", "venv", "__pycache__", ".ipynb_checkpoints", "work"))
        if full:
            run(built, "ensure_source_files.py")
            for script in CLEAN:
                run(built, script)
        for script in ["test_crime.py", "analyse.py", "trajectory_checks.py"]:
            run(built, script)
        run(built, "budget_and_crime.py", "--write")
        run(built, "report_tables.py")
        run(built, "figures.py")
        if full:
            run(built, "analyze_peer.py")
            run(built, "audit_headlines.py")
        run(built, "verify_peer.py")
        if args.notebooks:
            run(built, "make_notebooks.py", "--in-process")
        run(built, "report_tables.py", "--check")
        if args.notebooks:
            run(built, "validate_deliverables.py")
        files = compare_csvs(ROOT, built)
        figure_files(built)
        compare_charts(ROOT, built)
        print(f"Release checks passed. All {files} clean and result CSVs agreed with the release copy. "
              f"All {2 * len(FIGURES)} chart exports matched at reading scale.", flush=True)
        if full:
            print("Rebuilt the clean inputs from the pinned source vintage and reran the independent estimates.")
        if args.notebooks:
            print("Executed and checked all three notebooks in fresh kernels.")


if __name__ == "__main__":
    main()
