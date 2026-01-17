"""
Generate the project's analysis images from the cleaned dataset.

Input (default): data/cleaned/cleaned_data.csv
Output:          images/image_*.png (matches Readme.md references)
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Create visualization images from cleaned data.")
    p.add_argument("--input", default="data/cleaned/cleaned_data.csv", help="Cleaned CSV path.")
    p.add_argument("--output-dir", default="images", help="Directory for output PNGs.")
    return p.parse_args()


def parse_ram_gb(value: object) -> float | None:
    if value is None:
        return None
    s = str(value).strip()
    if not s or s.lower() == "null":
        return None
    m = re.search(r"([0-9]+)\s*GB", s, flags=re.IGNORECASE)
    if m:
        return float(m.group(1))
    try:
        return float(s)
    except ValueError:
        return None


def parse_storage_gb(value: object) -> float | None:
    if value is None:
        return None
    s = str(value).strip()
    if not s or s.lower() == "null":
        return None
    m_gb = re.search(r"([0-9]+)\s*GB", s, flags=re.IGNORECASE)
    if m_gb:
        return float(m_gb.group(1))
    m_tb = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*TB", s, flags=re.IGNORECASE)
    if m_tb:
        return float(m_tb.group(1)) * 1024.0
    try:
        return float(s)
    except ValueError:
        return None


def savefig(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=180)
    plt.close()

def remove_legend_if_present() -> None:
    ax = plt.gca()
    leg = getattr(ax, "legend_", None)
    if leg is not None:
        leg.remove()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path)

    # For numeric feature plots
    df = df.copy()
    if "ram" in df.columns:
        df["ram_gb"] = df["ram"].apply(parse_ram_gb)
    if "storage" in df.columns:
        df["storage_gb"] = df["storage"].apply(parse_storage_gb)

    sns.set_theme(style="whitegrid")

    # 1) Distribution of laptop prices
    plt.figure(figsize=(10, 6))
    sns.histplot(df["price"], bins=30, kde=True)
    plt.title("Distribution of Laptop Prices")
    plt.xlabel("Price")
    plt.ylabel("Frequency")
    savefig(out_dir / "image_1_1.png")

    plt.figure(figsize=(10, 6))
    sns.boxplot(x="brand_name", y="price", data=df, hue="brand_name", palette="deep")
    remove_legend_if_present()
    plt.title("Price Distribution by Brand")
    plt.xlabel("Brand")
    plt.ylabel("Price")
    plt.xticks(rotation=45)
    savefig(out_dir / "image_1_2.png")

    # 2) Price vs features
    plt.figure(figsize=(10, 6))
    if "ram_gb" in df.columns:
        sns.scatterplot(x="ram_gb", y="price", data=df, hue="cpu")
        plt.xlabel("RAM (GB)")
    else:
        sns.scatterplot(x="ram", y="price", data=df, hue="cpu")
        plt.xlabel("RAM")
    plt.title("Price vs. RAM")
    plt.ylabel("Price")
    savefig(out_dir / "image_2_1.png")

    plt.figure(figsize=(10, 6))
    if "storage_gb" in df.columns:
        sns.scatterplot(x="storage_gb", y="price", data=df, hue="cpu")
        plt.xlabel("Storage (GB)")
    else:
        sns.scatterplot(x="storage", y="price", data=df, hue="cpu")
        plt.xlabel("Storage")
    plt.title("Price vs. Storage")
    plt.ylabel("Price")
    savefig(out_dir / "image_2_2.png")

    # 3) Brand market share
    plt.figure(figsize=(8, 5))
    sns.countplot(x="brand_name", data=df, hue="brand_name", palette="bright")
    remove_legend_if_present()
    plt.title("Laptop Count by Brand")
    plt.xlabel("Brand")
    plt.ylabel("Count")
    plt.xticks(rotation=45)
    savefig(out_dir / "image_3_1.png")

    plt.figure(figsize=(8, 5))
    brand_counts = df["brand_name"].value_counts()
    plt.pie(brand_counts.values, labels=brand_counts.index, autopct="%1.1f%%")
    plt.title("Brand Share of Laptops")
    savefig(out_dir / "image_3_2.png")

    # 4) Average price by brand and RAM/Storage (categorical)
    plt.figure(figsize=(10, 6))
    sns.barplot(x="brand_name", y="price", data=df, hue="ram", errorbar=None, palette="bright")
    plt.title("Average Price by Brand and RAM")
    plt.xlabel("Brand Name")
    plt.ylabel("Price")
    plt.xticks(rotation=45)
    savefig(out_dir / "image_4_1.png")

    plt.figure(figsize=(10, 6))
    sns.barplot(
        x="brand_name", y="price", data=df, hue="storage", errorbar=None, palette="bright"
    )
    plt.title("Average Price by Brand and Storage")
    plt.xlabel("Brand Name")
    plt.ylabel("Price")
    plt.xticks(rotation=45)
    savefig(out_dir / "image_4_2.png")

    # 5) Operating system analysis
    plt.figure(figsize=(10, 5))
    order = df["operating_system"].value_counts().index
    sns.countplot(
        x="operating_system", data=df, order=order, hue="operating_system", palette="seismic"
    )
    remove_legend_if_present()
    plt.title("Laptop Count by Operating System")
    plt.xlabel("Operating System")
    plt.ylabel("Count")
    plt.xticks(rotation=45, ha="right")
    savefig(out_dir / "image_5_1.png")

    plt.figure(figsize=(8, 5))
    os_counts = df["operating_system"].value_counts()
    plt.pie(os_counts.values, labels=os_counts.index, autopct="%1.1f%%")
    plt.title("Operating System Share of Laptops")
    savefig(out_dir / "image_5_2.png")

    # 6) Rating analysis
    plt.figure(figsize=(10, 6))
    sns.boxplot(x="brand_name", y="rating", data=df, hue="brand_name", palette="coolwarm")
    remove_legend_if_present()
    plt.title("Rating Distribution by Brand")
    plt.xlabel("Brand")
    plt.ylabel("Rating")
    plt.xticks(rotation=45)
    savefig(out_dir / "image_6_1.png")

    plt.figure(figsize=(10, 6))
    sns.barplot(
        x="brand_name", y="rating", data=df, hue="brand_name", errorbar=None, palette="coolwarm"
    )
    remove_legend_if_present()
    plt.title("Average Rating by Brand")
    plt.xlabel("Brand")
    plt.ylabel("Rating")
    plt.xticks(rotation=45)
    savefig(out_dir / "image_6_2.png")

    # 7) Review analysis
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x="reviews", y="rating", data=df, hue="brand_name", palette="viridis")
    plt.title("Number of Reviews vs Rating")
    plt.xlabel("Number of Reviews")
    plt.ylabel("Rating")
    savefig(out_dir / "image_7_1.png")

    plt.figure(figsize=(10, 6))
    sns.barplot(
        x="brand_name", y="reviews", data=df, hue="brand_name", errorbar=None, palette="viridis"
    )
    remove_legend_if_present()
    plt.title("Average Number of Reviews by Brand")
    plt.xlabel("Brand")
    plt.ylabel("Number of Reviews")
    plt.xticks(rotation=45)
    savefig(out_dir / "image_7_2.png")

    # 8) CPU analysis
    plt.figure(figsize=(10, 6))
    cpu_order = df["cpu"].value_counts().index
    sns.countplot(y="cpu", data=df, order=cpu_order, hue="cpu", palette="coolwarm")
    remove_legend_if_present()
    plt.title("Laptop Count by CPU")
    plt.xlabel("Count")
    plt.ylabel("CPU")
    savefig(out_dir / "image_8_1.png")

    plt.figure(figsize=(10, 6))
    cpu_avg = df.groupby("cpu", as_index=False)["price"].mean().sort_values("price", ascending=False)
    sns.barplot(
        x="cpu", y="price", data=cpu_avg, hue="cpu", palette="coolwarm", errorbar=None
    )
    remove_legend_if_present()
    plt.title("Average Price by CPU")
    plt.xlabel("CPU")
    plt.ylabel("Average Price")
    plt.xticks(rotation=45, ha="right")
    savefig(out_dir / "image_8_2.png")

    print(f"Wrote images to: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

