#!/usr/bin/env python3
"""Twilog CSV -> <output-dir>/<year>/<year>-<month>.csv (date,text,url).

Own posts only; liked posts by others dropped by URL check.
Output directory is separate from username, which can change.

Usage: python3 twilog.py -o <output-dir> <username>
"""
import argparse
import csv
import glob
import html
from collections import defaultdict
from pathlib import Path

# Script directory anchors all paths.
root = Path(__file__).resolve().parent

# Formal CLI: one username, required output directory option.
parser = argparse.ArgumentParser()
parser.add_argument("username", help="X username")
parser.add_argument(
    "-o", "--output-dir", required=True, help="output directory, e.g. en"
)
args = parser.parse_args()
username, output_dir = args.username, args.output_dir

# Rows grouped by (year, month); counts for final report.
rows = defaultdict(list)
kept = excluded = 0

# Read every Twilog export for this username.
for path in sorted(glob.glob(str(root / f"{username}-*.csv"))):
    for row in csv.reader(open(path, newline="", encoding="utf-8")):
        # Twilog columns: url, date, body at indexes 1, 2, 3.
        url, date, body = row[1], row[2], row[3]

        # Drop liked posts by other people.
        if not url.startswith(f"https://x.com/{username}/"):
            excluded += 1
            continue

        # ISO 8601 with JST offset; body verbatim but unescaped.
        iso_date = date.replace(" ", "T") + "+09:00"
        rows[(date[:4], date[5:7])].append([iso_date, html.unescape(body), url])
        kept += 1

# Write one CSV per month, oldest first.
for (year, month), month_rows in sorted(rows.items()):
    out = root / output_dir / year
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{year}-{month}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["date", "text", "url"])
        writer.writerows(sorted(month_rows))

# Report kept and excluded counts.
print(f"{username}: kept {kept}, excluded {excluded}")
