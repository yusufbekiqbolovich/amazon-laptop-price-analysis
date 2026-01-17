"""
Clean the raw scraped laptop dataset into an analysis-ready CSV.

Input (default):  data/raw/laptop_data.csv
Output (default): data/cleaned/cleaned_data.csv

This script is a reproducible version of the transformations in `notebooks/data_cleaning.ipynb`.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Clean raw laptop CSV into a cleaned dataset.")
    p.add_argument("--input", default="data/raw/laptop_data.csv", help="Raw CSV path.")
    p.add_argument(
        "--output",
        default="data/cleaned/cleaned_data.csv",
        help="Cleaned CSV output path.",
    )
    p.add_argument(
        "--rupee-to-usd-rate",
        type=float,
        default=0.012,
        help="Conversion rate from INR to USD (default: 0.012).",
    )
    return p.parse_args()


def fix_screen_size(value: object) -> float | None:
    """
    Convert screen size strings like '39.6 Centimetres' or '15.6 Inches' to inches (float).
    Returns None if parsing fails.
    """
    if value is None:
        return None
    s = str(value).strip()
    if not s or s.lower() == "null":
        return None

    # Examples: "39.6 Centimetres", "15.6 Inches"
    cm_match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*Centimetres", s, flags=re.IGNORECASE)
    if cm_match:
        cm = float(cm_match.group(1))
        return round(cm / 2.54, 1)

    in_match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*Inches", s, flags=re.IGNORECASE)
    if in_match:
        return float(in_match.group(1))

    # Fallback: try raw float
    try:
        return float(s)
    except ValueError:
        return None


def fix_price(value: object) -> float | None:
    if value is None:
        return None
    s = str(value).strip()
    if not s or s.lower() == "null":
        return None
    s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def fix_reviews(value: object) -> float | None:
    if value is None:
        return None
    s = str(value).strip()
    if not s or s.lower() == "null":
        return None
    s = s.replace(",", "")
    s = s.replace("ratings", "").replace("rating", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path)

    # Screen size
    if "screen_size" in df.columns:
        df["screen_size"] = df["screen_size"].apply(fix_screen_size)
        df["screen_size"] = pd.to_numeric(df["screen_size"], errors="coerce")

    # Storage: replace literal "Null" with mode (most common value)
    if "storage" in df.columns:
        if (df["storage"] == "Null").any():
            mode_val = df.loc[df["storage"] != "Null", "storage"].value_counts().idxmax()
            df["storage"] = df["storage"].replace("Null", mode_val)

    # Price: clean, fill missing with median, convert INR -> USD, round to integer dollars
    if "price" in df.columns:
        df["price"] = df["price"].apply(fix_price)
        df["price"] = pd.to_numeric(df["price"], errors="coerce")
        df["price"] = df["price"].fillna(df["price"].median())
        df["price"] = (df["price"] * float(args.rupee_to_usd_rate)).round(0).astype(int)

    # Rating: numeric, fill missing with mean (1 decimal)
    if "rating" in df.columns:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        df["rating"] = df["rating"].fillna(round(float(df["rating"].mean()), 1))

    # Reviews: numeric, fill missing with mean, cast to int
    if "reviews" in df.columns:
        df["reviews"] = df["reviews"].apply(fix_reviews)
        df["reviews"] = pd.to_numeric(df["reviews"], errors="coerce")
        df["reviews"] = df["reviews"].fillna(round(float(df["reviews"].mean()), 0)).astype(int)

    df.to_csv(output_path, index=False)
    print(f"Wrote cleaned dataset to: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

