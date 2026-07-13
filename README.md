# Task_01_Descriptive_Stats

Descriptive statistics for the 2024 U.S. Presidential Facebook political ads
dataset, computed two independent ways: once in pure Python (standard library
only) and once with pandas. The two implementations are built to arrive at the
same numbers through different means, and the comparison between them is a core
part of the exercise.

## What this project does

The dataset holds 246,745 Facebook ad purchases from the 2024 presidential
cycle. Each row is one ad that mentions at least one presidential candidate,
along with spend, impressions, audience size, and a set of message and topic
classifications produced by the Illuminating project.

This repo:

- Loads and parses the raw CSV.
- Computes count, mean, min, max, standard deviation, and median for numeric
  columns.
- Computes count, unique count, mode, mode frequency, and the top 5 values for
  categorical columns.
- Reports total rows, total columns, missing values per column, and an inferred
  type for every column.
- Does all of the above once with only the standard library and once with
  pandas, then checks that the numeric results agree.
- Produces four charts of the main findings.

## Repository layout

```
Task_01_Descriptive_Stats/
├── pure_python_stats.py     # Phase 1: standard-library-only analysis
├── pandas_stats.py          # Phase 2: pandas analysis
├── visualize.py             # Bonus 1: charts
├── requirements.txt         # deps for the pandas + viz scripts
├── README.md                # this file
├── FINDINGS.md              # Phase 3: narrative of what the data shows
├── COMPARISON.md            # reflection on the two approaches
├── outputs/                 # saved text reports from both scripts
│   ├── pure_python_output.txt
│   └── pandas_output.txt
└── visualizations/          # saved PNG charts
    ├── spend_over_time.png
    ├── top_spenders.png
    ├── spend_distribution.png
    └── candidate_mentions.png
```

## Getting the data

The dataset is **not** included in this repository, by design.

1. Download `fb_ads_president_scored_anon.csv` from the course data source:
   [2024 Facebook Political Ads (Google Drive)](https://drive.google.com/drive/folders/1e9FnDRyA-MWt_wLQHCctS5Dw60iC87oW?usp=sharing)
2. Place it anywhere you like and point the scripts at it with `--input`. A
   common choice is a local `data/` folder (already in `.gitignore`).

No file paths are hardcoded; every script takes the CSV location as an argument.

## How to run

The pure Python script has no dependencies:

```bash
python pure_python_stats.py --input data/fb_ads_president_scored_anon.csv \
    --output outputs/pure_python_output.txt
```

For the pandas and visualization scripts, install dependencies first:

```bash
pip install -r requirements.txt

python pandas_stats.py --input data/fb_ads_president_scored_anon.csv \
    --output outputs/pandas_output.txt

python visualize.py --input data/fb_ads_president_scored_anon.csv \
    --outdir visualizations
```

Omitting `--output` prints the report to the terminal instead of a file.

## A note on the tricky columns

Three columns are not plain numbers. `spend`, `impressions`, and
`estimated_audience_size` are stored as stringified Python dicts, for example:

```
{'lower_bound': '200', 'upper_bound': '299'}
```

Facebook publishes these figures as ranges, not exact values. Both scripts
parse each of these into three derived numeric columns: `<col>_lower`,
`<col>_upper`, and `<col>_midpoint` (the average of the bounds). All spend and
impression statistics in this project are computed on the midpoint estimate.
This means totals are estimates, not exact dollar figures, which is the best any
analysis of this data can do. The parsing uses `ast.literal_eval`, never
`eval`, so it is safe against code injection.

## Summary of findings

Full detail is in [FINDINGS.md](FINDINGS.md). The headlines:

- Estimated total spend across all ads is roughly **$262 million**.
- Spending is **highly concentrated**: the top 10 advertisers account for about
  63% of all spend, and the top 100 for about 89%, out of 4,546 advertisers.
- The single largest advertiser page by spend is the Kamala Harris campaign,
  followed by Joe Biden and Donald Trump.
- Spending **ramps sharply toward Election Day**: October 2024 alone accounts
  for about $85 million, roughly a third of the entire cycle's spend.
- Donald Trump is the most-mentioned figure across ads, ahead of Kamala Harris.
- The most common issue topics are the economy, health, and social/cultural
  issues.

## Comparison of the two approaches

Full detail is in [COMPARISON.md](COMPARISON.md). In short: the numeric results
match to four decimal places once both scripts parse the bounded-dict columns
the same way. The pure Python version forced explicit decisions about type
inference, missing values, and the dict columns that pandas would otherwise have
made silently, which is precisely the point of writing it first.

## Reproducibility

- No hardcoded paths; the CSV location is always an argument.
- Dependencies are pinned in `requirements.txt`; the pure Python script needs
  none.
- Saved reports and charts are committed under `outputs/` and `visualizations/`
  so results can be checked without rerunning.
