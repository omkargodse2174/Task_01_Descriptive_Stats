"""
pandas_stats.py
===============

Descriptive statistics for the 2024 Facebook Political Ads dataset using
pandas. This is the companion to pure_python_stats.py; the two scripts are
designed to arrive at the same statistical truths through different means.

Why pandas (not Polars): pandas is the industry-standard reference toolkit
and its .describe() / value_counts() / info() outputs are what most reviewers
expect to see. Polars would be faster on 246k rows but the readability of the
comparison matters more than speed here.

Three columns are stringified dicts of the form
{'lower_bound': '200', 'upper_bound': '299'} (spend, impressions,
estimated_audience_size). pandas will not treat these as numeric on its own,
exactly like the pure Python version. We parse them into _lower/_upper/
_midpoint columns using the same logic so the numeric results line up.

Usage:
    python pandas_stats.py --input path/to/fb_ads_president_scored_anon.csv
    python pandas_stats.py --input data.csv --output outputs/pandas_output.txt
"""

import argparse
import ast

import pandas as pd

BOUNDED_DICT_COLUMNS = ["spend", "impressions", "estimated_audience_size"]


def parse_bounded_dict(value):
    """Return (lower, upper, midpoint) floats from a stringified bound dict."""
    if pd.isna(value):
        return (None, None, None)
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return (None, None, None)
    if not isinstance(parsed, dict):
        return (None, None, None)

    def to_float(x):
        try:
            return float(str(x).replace(",", "").replace("$", ""))
        except (ValueError, TypeError):
            return None

    lower = to_float(parsed.get("lower_bound"))
    upper = to_float(parsed.get("upper_bound"))
    if lower is not None and upper is not None:
        mid = (lower + upper) / 2.0
    elif lower is not None:
        mid = lower
    elif upper is not None:
        mid = upper
    else:
        mid = None
    return (lower, upper, mid)


def expand_bounded_columns(df):
    """Add _lower/_upper/_midpoint numeric columns for each bounded-dict column."""
    for base in BOUNDED_DICT_COLUMNS:
        if base in df.columns:
            expanded = df[base].apply(parse_bounded_dict)
            df[f"{base}_lower"] = [t[0] for t in expanded]
            df[f"{base}_upper"] = [t[1] for t in expanded]
            df[f"{base}_midpoint"] = [t[2] for t in expanded]
    return df


def build_report(path):
    """Run the pandas analysis and return the report as a string."""
    lines = []

    def out(text=""):
        lines.append(str(text))

    # Load. low_memory=False avoids mixed-dtype chunk warnings on a wide file.
    df = pd.read_csv(path, low_memory=False)
    df = expand_bounded_columns(df)

    out("=" * 78)
    out("PANDAS DESCRIPTIVE STATISTICS")
    out("2024 Facebook Political Ads dataset")
    out("=" * 78)
    out()
    out(f"Source file   : {path}")
    out(f"Shape         : {df.shape[0]:,} rows x {df.shape[1]} columns "
        f"(includes derived _lower/_upper/_midpoint columns)")
    out()

    # ---- Structure: dtypes ---------------------------------------------
    out("-" * 78)
    out("COLUMN DTYPES (as inferred by pandas)")
    out("-" * 78)
    for name, dtype in df.dtypes.items():
        out(f"  {name:45s} {dtype}")
    out()

    # ---- df.info() ------------------------------------------------------
    out("-" * 78)
    out("DataFrame.info()")
    out("-" * 78)
    import io
    buf = io.StringIO()
    df.info(buf=buf, show_counts=True)
    out(buf.getvalue())

    # ---- Missing values -------------------------------------------------
    out("-" * 78)
    out("MISSING VALUES PER COLUMN (count and percent)")
    out("-" * 78)
    total = len(df)
    miss = df.isna().sum()
    for name in df.columns:
        m = int(miss[name])
        if m:
            out(f"  {name:45s} {m:>8,}  ({100.0 * m / total:5.2f}%)")
    if int(miss.sum()) == 0:
        out("  (no missing values detected)")
    out()

    # ---- Numeric describe ----------------------------------------------
    out("=" * 78)
    out("NUMERIC SUMMARY  --  DataFrame.describe()")
    out("=" * 78)
    numeric_desc = df.describe().transpose()
    # Add median explicitly (describe already gives 50% but we label it).
    with pd.option_context("display.max_rows", None,
                           "display.max_columns", None,
                           "display.width", 200,
                           "display.float_format", lambda v: f"{v:,.4f}"):
        out(numeric_desc.to_string())
    out()

    # ---- Categorical describe ------------------------------------------
    out("=" * 78)
    out("NON-NUMERIC SUMMARY  --  describe(include='object')")
    out("=" * 78)
    object_cols = df.select_dtypes(include="object")
    if not object_cols.empty:
        with pd.option_context("display.max_rows", None,
                               "display.max_columns", None,
                               "display.width", 200):
            out(object_cols.describe().transpose().to_string())
    out()

    # ---- value_counts / nunique for categorical ------------------------
    out("=" * 78)
    out("CATEGORICAL DETAIL  --  nunique() and top 5 value_counts()")
    out("=" * 78)
    for name in object_cols.columns:
        out()
        out(f"[{name}]")
        out(f"  nunique : {df[name].nunique():,}")
        out("  top 5   :")
        vc = df[name].value_counts().head(5)
        for val, freq in vc.items():
            disp = str(val)
            if len(disp) > 50:
                disp = disp[:47] + "..."
            out(f"      {freq:>8,}  {disp}")
    out()

    out("=" * 78)
    out("END OF REPORT")
    out("=" * 78)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Pandas descriptive statistics for the FB political ads dataset."
    )
    parser.add_argument("--input", "-i", required=True,
                        help="Path to fb_ads_president_scored_anon.csv")
    parser.add_argument("--output", "-o", default=None,
                        help="Optional path to write the report. Prints to stdout if omitted.")
    args = parser.parse_args()

    report = build_report(args.input)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report + "\n")
        print(f"Report written to {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
