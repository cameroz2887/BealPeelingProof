#!/usr/bin/env python3
"""
coverage_summary.py
===================

Compute coverage statistics for the microbox tables.

This script reads the S1 and S2 tables, aggregates the number of rows
killed by each rule, and writes summary files describing the overall
coverage and rule histogram.  The summary is saved to two files:

* ``coverage_summary.txt`` – A human‑readable summary of total rows,
  contradictions vs undecided, and the distribution of killers.
* ``rule_histogram.txt`` – A list of killers sorted by descending count,
  along with the number of rows each killer eliminates.

Usage::

    python3 coverage_summary.py \
        --s1_table path/to/Table_S1_mod120.csv \
        --s2_table path/to/Table_S2_mod120.csv \
        --out_summary coverage_summary.txt \
        --out_histogram rule_histogram.txt

If output paths are omitted the summaries are printed to stdout.
"""
import argparse
import pandas as pd
import sys
import os
from collections import Counter


def compute_histogram(df):
    """Compute a histogram of the ``killer`` column in the given DataFrame."""
    c = Counter(df["killer"].tolist())
    return c


def write_summary(summary_path, hist, total_rows, undecided_rows):
    """Write a coverage summary to a file."""
    lines = []
    lines.append(f"Total rows: {total_rows}")
    lines.append(f"Contradictions: {total_rows - undecided_rows}")
    lines.append(f"Undecided: {undecided_rows}")
    lines.append("")
    lines.append("Kill rule distribution:")
    for rule, count in hist.most_common():
        lines.append(f"  {rule}: {count}")
    text = "\n".join(lines)
    if summary_path:
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)


def write_histogram(hist_path, hist):
    """Write the histogram to a file sorted by descending count."""
    lines = []
    for rule, count in hist.most_common():
        lines.append(f"{rule}\t{count}")
    text = "\n".join(lines)
    if hist_path:
        with open(hist_path, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)


def main():
    parser = argparse.ArgumentParser(description="Compute coverage statistics for microbox tables.")
    parser.add_argument("--s1_table", required=True, help="Path to Table_S1_mod120.csv")
    parser.add_argument("--s2_table", required=True, help="Path to Table_S2_mod120.csv")
    parser.add_argument("--s3_table", required=False, default="", help="Path to Table_S3_mod120.csv")
    parser.add_argument("--out_summary", default="", help="Output path for coverage summary TXT")
    parser.add_argument("--out_histogram", default="", help="Output path for rule histogram TXT")
    args = parser.parse_args()
    df_s1 = pd.read_csv(args.s1_table)
    df_s2 = pd.read_csv(args.s2_table)
    df_s3 = pd.read_csv(args.s3_table) if args.s3_table and os.path.exists(args.s3_table) else pd.DataFrame()
    frames = [df_s1, df_s2]
    if not df_s3.empty:
        frames.append(df_s3)
    df_all = pd.concat(frames, ignore_index=True)
    total = len(df_all)
    undecided = (df_all["status"] == "UNDECIDED").sum()
    combined = sum((compute_histogram(df) for df in frames), Counter())
    write_summary(args.out_summary or None, combined, total, undecided)
    write_histogram(args.out_histogram or None, combined)


if __name__ == "__main__":
    main()