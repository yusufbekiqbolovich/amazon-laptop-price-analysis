"""
Run the full local pipeline:
  raw CSV -> cleaned CSV -> saved images
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Run data cleaning + visualization pipeline.")
    p.add_argument("--raw", default="data/raw/laptop_data.csv", help="Raw CSV path.")
    p.add_argument("--cleaned", default="data/cleaned/cleaned_data.csv", help="Cleaned CSV path.")
    p.add_argument("--images-dir", default="images", help="Images output dir.")
    return p.parse_args()


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def main() -> int:
    args = parse_args()
    raw = Path(args.raw)
    cleaned = Path(args.cleaned)
    images_dir = Path(args.images_dir)

    run([sys.executable, "scripts/clean_data.py", "--input", str(raw), "--output", str(cleaned)])
    run([sys.executable, "scripts/make_visualizations.py", "--input", str(cleaned), "--output-dir", str(images_dir)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

