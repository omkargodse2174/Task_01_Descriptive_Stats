"""
visualize.py  (Bonus 1)
=======================

Generates the charts referenced in the README / FINDINGS for the 2024
Facebook Political Ads dataset. Uses pandas + matplotlib only.

Produces four PNGs in the --outdir directory:
  1. spend_over_time.png        line chart, estimated spend by month
  2. top_spenders.png           bar chart, top 15 advertisers by spend
  3. spend_distribution.png     histogram of per-ad spend midpoint (log x)
  4. candidate_mentions.png     bar chart, most-mentioned candidates

Usage:
    python visualize.py --input path/to/fb_ads_president_scored_anon.csv
    python visualize.py --input data.csv --outdir visualizations
"""

import argparse
import ast
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")  # headless / no display required
import matplotlib.pyplot as plt
import pandas as pd

BOUNDED_DICT_COLUMNS = ["spend", "impressions", "estimated_audience_size"]


def midpoint(value):
    try:
        d = ast.literal_eval(value)
        return (float(d["lower_bound"]) + float(d["upper_bound"])) / 2.0
    except Exception:
        return None


def load(path):
    df = pd.read_csv(path, low_memory=False)
    df["spend_mid"] = df["spend"].apply(midpoint)
    df["creation"] = pd.to_datetime(df["ad_creation_time"], errors="coerce")
    return df


def chart_spend_over_time(df, outdir):
    monthly = (
        df.dropna(subset=["creation"])
        .set_index("creation")
        .resample("ME")["spend_mid"]
        .sum()
        / 1_000_000.0
    )
    # Focus on the active campaign window for readability.
    monthly = monthly[monthly.index >= "2023-07-01"]
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly.index, monthly.values, marker="o", linewidth=2, color="#1f4e79")
    ax.set_title("Estimated Facebook Political Ad Spend by Month (2024 cycle)")
    ax.set_ylabel("Estimated spend (USD millions)")
    ax.set_xlabel("Month")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(outdir, "spend_over_time.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def chart_top_spenders(df, outdir):
    top = (
        df.groupby("page_name")["spend_mid"].sum().sort_values(ascending=False).head(15)
        / 1_000_000.0
    )
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(top.index[::-1], top.values[::-1], color="#2e75b6")
    ax.set_title("Top 15 Advertisers by Estimated Spend")
    ax.set_xlabel("Estimated spend (USD millions)")
    fig.tight_layout()
    path = os.path.join(outdir, "top_spenders.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def chart_spend_distribution(df, outdir):
    vals = df["spend_mid"].dropna()
    vals = vals[vals > 0]
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.hist(vals, bins=60, color="#c55a11", log=True)
    ax.set_xscale("log")
    ax.set_title("Distribution of Per-Ad Spend (midpoint estimate)")
    ax.set_xlabel("Spend per ad (USD, log scale)")
    ax.set_ylabel("Number of ads (log scale)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(outdir, "spend_distribution.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def chart_candidate_mentions(df, outdir):
    counter = Counter()
    for v in df["illuminating_mentions"].dropna():
        try:
            for m in ast.literal_eval(v):
                counter[m] += 1
        except Exception:
            pass
    top = counter.most_common(10)
    names = [n for n, _ in top][::-1]
    counts = [c for _, c in top][::-1]
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(names, counts, color="#548235")
    ax.set_title("Most-Mentioned Figures in Facebook Political Ads")
    ax.set_xlabel("Number of ads mentioning")
    fig.tight_layout()
    path = os.path.join(outdir, "candidate_mentions.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def main():
    parser = argparse.ArgumentParser(description="Generate visualizations for the FB ads dataset.")
    parser.add_argument("--input", "-i", required=True,
                        help="Path to fb_ads_president_scored_anon.csv")
    parser.add_argument("--outdir", "-o", default="visualizations",
                        help="Directory to write PNG files (default: visualizations)")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    df = load(args.input)

    paths = [
        chart_spend_over_time(df, args.outdir),
        chart_top_spenders(df, args.outdir),
        chart_spend_distribution(df, args.outdir),
        chart_candidate_mentions(df, args.outdir),
    ]
    print("Saved:")
    for p in paths:
        print("  " + p)


if __name__ == "__main__":
    main()
