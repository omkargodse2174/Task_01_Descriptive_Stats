"""
pure_python_stats.py
====================

Descriptive statistics for the 2024 Facebook Political Ads dataset using
ONLY the Python standard library (csv, math, collections, ast, argparse).

No pandas, no numpy, no third-party packages.

The point of this script is understanding, not speed. Every statistic is
computed by hand so the edge cases that DataFrame.describe() hides from you
are handled explicitly:

  * missing / empty values
  * "numeric" columns that contain non-numeric strings
  * columns that are entirely empty
  * columns with a single unique value

Three columns in this dataset are not plain numbers. They are stringified
Python dicts of the form {'lower_bound': '200', 'upper_bound': '299'}
(spend, impressions, estimated_audience_size). We expand each of these into
two derived numeric columns (_lower and _upper) plus a midpoint estimate so
that meaningful numeric statistics can be computed. This decision is
documented in COMPARISON.md.

Usage:
    python pure_python_stats.py --input path/to/fb_ads_president_scored_anon.csv
    python pure_python_stats.py --input data.csv --output outputs/pure_python_output.txt

If --output is omitted, results are printed to stdout.
"""

import argparse
import ast
import csv
import math
import sys
from collections import Counter

# Some individual ad text / message fields can exceed the default csv field
# size limit. Raise it so the reader never chokes on a long field.
csv.field_size_limit(min(sys.maxsize, 2**31 - 1))


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Columns stored as stringified dicts: {'lower_bound': '..', 'upper_bound': '..'}
# We expand each into <col>_lower, <col>_upper and <col>_midpoint.
BOUNDED_DICT_COLUMNS = ["spend", "impressions", "estimated_audience_size"]

# Tokens that should be treated as "missing" regardless of column.
MISSING_TOKENS = {"", "na", "n/a", "nan", "none", "null"}


# ---------------------------------------------------------------------------
# Value helpers
# ---------------------------------------------------------------------------

def is_missing(value):
    """True if a raw string value should count as missing."""
    if value is None:
        return True
    return value.strip().lower() in MISSING_TOKENS


def try_float(value):
    """
    Attempt to interpret a string as a float.

    Handles thousands separators and currency-style strings such as
    "$1,234.56". Returns None if the value is not numeric.
    """
    if is_missing(value):
        return None
    cleaned = value.strip().replace(",", "").replace("$", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_bounded_dict(value):
    """
    Parse a stringified dict like "{'lower_bound': '200', 'upper_bound': '299'}".

    Returns (lower, upper, midpoint) as floats, using None for any part that
    is missing or unparseable. ast.literal_eval is used instead of eval so the
    parsing is safe against arbitrary code execution.
    """
    if is_missing(value):
        return None, None, None
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return None, None, None
    if not isinstance(parsed, dict):
        return None, None, None

    lower = try_float(str(parsed.get("lower_bound", "")))
    upper = try_float(str(parsed.get("upper_bound", "")))

    if lower is not None and upper is not None:
        midpoint = (lower + upper) / 2.0
    elif lower is not None:
        midpoint = lower
    elif upper is not None:
        midpoint = upper
    else:
        midpoint = None
    return lower, upper, midpoint


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def compute_numeric_stats(values):
    """
    Compute descriptive statistics for a list of raw string values that are
    expected to be numeric.

    Returns a dict of stats. Non-numeric and missing entries are skipped so
    the function never crashes on dirty data.
    """
    numbers = []
    for v in values:
        f = try_float(v) if isinstance(v, str) else (v if isinstance(v, (int, float)) else None)
        if f is not None:
            numbers.append(f)

    stats = {
        "count": len(numbers),
        "mean": None,
        "min": None,
        "max": None,
        "std": None,
        "median": None,
    }
    if not numbers:
        return stats

    n = len(numbers)
    total = 0.0
    for x in numbers:
        total += x
    mean = total / n

    # Sample standard deviation (n - 1). With a single value std is 0.
    if n > 1:
        sq = 0.0
        for x in numbers:
            sq += (x - mean) ** 2
        variance = sq / (n - 1)
        std = math.sqrt(variance)
    else:
        std = 0.0

    ordered = sorted(numbers)
    mid = n // 2
    if n % 2 == 1:
        median = ordered[mid]
    else:
        median = (ordered[mid - 1] + ordered[mid]) / 2.0

    stats.update(
        {
            "mean": mean,
            "min": ordered[0],
            "max": ordered[-1],
            "std": std,
            "median": median,
        }
    )
    return stats


def compute_categorical_stats(values):
    """
    Compute descriptive statistics for a list of raw string values treated as
    categorical. Missing values are excluded from counts.
    """
    present = [v.strip() for v in values if not is_missing(v)]
    counter = Counter(present)

    stats = {
        "count": len(present),
        "unique": len(counter),
        "mode": None,
        "mode_freq": 0,
        "top5": [],
    }
    if counter:
        mode_value, mode_freq = counter.most_common(1)[0]
        stats["mode"] = mode_value
        stats["mode_freq"] = mode_freq
        stats["top5"] = counter.most_common(5)
    return stats


def infer_type(values, sample_size=1000):
    """
    Infer the apparent type of a column from a sample of its non-missing values.

    Returns one of: "empty", "numeric", "categorical".
    A column is called numeric only if EVERY non-missing sampled value parses
    as a number. This is deliberately strict so a mostly-numeric column with
    stray text is flagged as categorical rather than silently coerced.
    """
    present = [v for v in values if not is_missing(v)]
    if not present:
        return "empty"

    sample = present[:sample_size]
    numeric_hits = sum(1 for v in sample if try_float(v) is not None)
    if numeric_hits == len(sample):
        return "numeric"
    return "categorical"


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

def load_columns(path):
    """
    Load the CSV into a dict of column_name -> list of raw string values,
    using csv.DictReader so quoting and embedded commas are handled correctly.

    The three bounded-dict columns are expanded into derived numeric columns.
    Returns (columns, header_order, total_rows).
    """
    columns = {}
    header_order = []
    total_rows = 0

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

        for name in fieldnames:
            columns[name] = []
            header_order.append(name)

        # Pre-register derived columns for the bounded dicts.
        derived_map = {}
        for base in BOUNDED_DICT_COLUMNS:
            if base in columns:
                lo, up, mid = f"{base}_lower", f"{base}_upper", f"{base}_midpoint"
                for d in (lo, up, mid):
                    columns[d] = []
                    header_order.append(d)
                derived_map[base] = (lo, up, mid)

        for row in reader:
            total_rows += 1
            for name in fieldnames:
                columns[name].append(row.get(name, ""))
            for base, (lo, up, mid) in derived_map.items():
                l, u, m = parse_bounded_dict(row.get(base, ""))
                columns[lo].append("" if l is None else repr(l))
                columns[up].append("" if u is None else repr(u))
                columns[mid].append("" if m is None else repr(m))

    return columns, header_order, total_rows


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def fmt(value):
    """Format a number for display, or return a dash for None."""
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:,.4f}"
    return str(value)


def build_report(path):
    """Run the full analysis and return the report as a single string."""
    columns, header_order, total_rows = load_columns(path)
    lines = []

    def out(text=""):
        lines.append(text)

    out("=" * 78)
    out("PURE PYTHON DESCRIPTIVE STATISTICS")
    out("2024 Facebook Political Ads dataset")
    out("=" * 78)
    out()
    out(f"Source file      : {path}")
    out(f"Total rows       : {total_rows:,}")
    out(f"Total columns    : {len(header_order)}  "
        f"(includes derived _lower/_upper/_midpoint columns)")
    out()

    # ---- Missing values per column -------------------------------------
    out("-" * 78)
    out("MISSING VALUES PER COLUMN")
    out("-" * 78)
    for name in header_order:
        vals = columns[name]
        miss = sum(1 for v in vals if is_missing(v))
        pct = (100.0 * miss / total_rows) if total_rows else 0.0
        if miss:
            out(f"  {name:45s} {miss:>8,}  ({pct:5.2f}%)")
    if not any(sum(1 for v in columns[n] if is_missing(v)) for n in header_order):
        out("  (no missing values detected)")
    out()

    # ---- Type inference -------------------------------------------------
    out("-" * 78)
    out("INFERRED COLUMN TYPES")
    out("-" * 78)
    inferred = {}
    for name in header_order:
        t = infer_type(columns[name])
        inferred[name] = t
        out(f"  {name:45s} {t}")
    out()

    # ---- Numeric columns ------------------------------------------------
    out("=" * 78)
    out("NUMERIC COLUMN STATISTICS")
    out("=" * 78)
    numeric_cols = [n for n in header_order if inferred[n] == "numeric"]
    for name in numeric_cols:
        s = compute_numeric_stats(columns[name])
        out()
        out(f"[{name}]")
        out(f"  count  : {s['count']:,}")
        out(f"  mean   : {fmt(s['mean'])}")
        out(f"  min    : {fmt(s['min'])}")
        out(f"  max    : {fmt(s['max'])}")
        out(f"  std    : {fmt(s['std'])}")
        out(f"  median : {fmt(s['median'])}")
    out()

    # ---- Categorical columns -------------------------------------------
    out("=" * 78)
    out("NON-NUMERIC / CATEGORICAL COLUMN STATISTICS")
    out("=" * 78)
    cat_cols = [n for n in header_order if inferred[n] in ("categorical", "empty")]
    for name in cat_cols:
        s = compute_categorical_stats(columns[name])
        out()
        out(f"[{name}]")
        out(f"  count       : {s['count']:,}")
        out(f"  unique      : {s['unique']:,}")
        mode_disp = s["mode"] if s["mode"] is not None else "-"
        if isinstance(mode_disp, str) and len(mode_disp) > 50:
            mode_disp = mode_disp[:47] + "..."
        out(f"  mode        : {mode_disp}  (freq {s['mode_freq']:,})")
        out(f"  top 5 values:")
        if s["top5"]:
            for val, freq in s["top5"]:
                disp = val if len(val) <= 50 else val[:47] + "..."
                out(f"      {freq:>8,}  {disp}")
        else:
            out("      (column is empty)")
    out()
    out("=" * 78)
    out("END OF REPORT")
    out("=" * 78)

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Pure-Python descriptive statistics for the FB political ads dataset."
    )
    parser.add_argument(
        "--input", "-i", required=True,
        help="Path to fb_ads_president_scored_anon.csv",
    )
    parser.add_argument(
        "--output", "-o", default=None,
        help="Optional path to write the report. Prints to stdout if omitted.",
    )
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
