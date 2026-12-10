"""Build the four reader-facing CSVs and check the GitHub Markdown tables.

Run from any directory. Default mode writes only the CSVs and checks the README.
With --check every file is read-only. Model outputs retain their published
precision in the CSVs. Rounding and currency scaling apply only to Markdown.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import statistics
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "tables"
EPS = "Edmonton EPS"
START, END = 2019, 2025
LEVEL, SAME, NEXT = "levels", "same year", "next year"


class Mismatch(ValueError):
    pass


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def by(rows, *fields):
    result = {}
    for row in rows:
        key = tuple(row[f] for f in fields)
        if key in result:
            raise Mismatch(f"Duplicate source key {key}")
        result[key] = row
    return result


def close(x, y, what):
    # Generated model files and the matched panel each retain ten significant digits.
    if not math.isclose(float(x), float(y), rel_tol=2e-9, abs_tol=2e-7):
        raise Mismatch(f"{what}: model output {x} disagrees with annual data {y}")


def signed(number, digits=1, suffix="%"):
    return f"{float(number):+.{digits}f}{suffix}"


@dataclass
class Table:
    file: str
    fields: list[str]
    header: list[str]
    rows: list[list[str]] = field(default_factory=list)
    display: list[list[str]] = field(default_factory=list)

    def add(self, row, display):
        self.rows.append(list(map(str, row)))
        self.display.append(list(map(str, display)))


def build():
    panel = by(read(ROOT / "data/clean/matched_annual_panel.csv"), "series", "year")
    period = by((r for r in read(OUTPUT / "period_changes.csv")
                 if (r["from_year"], r["to_year"]) == (str(START), str(END))),
                "series", "metric")
    models = by(read(OUTPUT / "associations.csv"), "series", "outcome", "timing")
    episodes = by((r for r in read(OUTPUT / "growth_episodes.csv")
                   if r["series"] == EPS and r["outcome"] == "violent"), "year")

    def value(series, year, metric):
        cell = panel.get((series, str(year)), {}).get(metric)
        return float(cell) if cell else math.nan

    def pct(series, year, metric):
        return 100 * (value(series, year, metric) / value(series, year - 1, metric) - 1)

    def end_values(series, metric):
        r = period[series, metric]
        start = value(series, START, metric)
        end = value(series, END, metric)
        for col, num in [("start", start), ("end", end),
                         ("percent_change", 100 * (end / start - 1))]:
            close(r[col], num, f"{series}, {metric}, {col}")
        return r["start"], r["end"], r["percent_change"]

    def correlation(series, outcome, timing):
        r = models[series, outcome, timing]
        x, y, matched = [], [], []
        for year in sorted(int(yr) for geo, yr in panel if geo == series):
            lag = int(timing == NEXT)
            a = value(series, year, "real_pc")
            b = value(series, year + lag, outcome + "_rate")
            if timing != LEVEL:
                a = math.log(a / value(series, year - 1, "real_pc"))
                b = math.log(b / value(series, year + lag - 1, outcome + "_rate"))
            if math.isfinite(a) and math.isfinite(b):
                x.append(a)
                y.append(b)
                matched.append(str(year))
        if len(x) != int(r["n"]) or matched != r["input_years"].split(","):
            raise Mismatch(f"Sample or years differ from {series}/{outcome}/{timing}")
        close(r["pearson_r"], statistics.correlation(x, y), f"{series}/{outcome}/{timing}")
        return r["pearson_r"], r["n"]

    endpoints = Table(
        "readme_1_endpoints.csv", ["measure", "unit", "year_2019", "year_2025", "change_pct"],
        ["Edmonton measure", str(START), str(END), "Change"])
    measures = [
        ("gross_actual_cad", "Actual gross operating spending, current CAD", "current CAD", "million"),
        ("real_total", "Actual gross operating spending, 2025 CAD", "2025 CAD", "million"),
        ("population", "Police-service population", "residents", "integer"),
        ("real_pc", "Real operating spending per resident, 2025 CAD", "2025 CAD per resident", "dollars"),
        ("violent_rate", "Violent incidents per 100,000 residents", "incidents per 100,000", "rate"),
        ("nonviolent_rate", "Nonviolent incidents per 100,000 residents", "incidents per 100,000", "rate")]
    formats = {"million": lambda n: f"${n/1e6:,.2f}m", "integer": lambda n: f"{n:,.0f}",
               "dollars": lambda n: f"${n:,.2f}", "rate": lambda n: f"{n:,.2f}"}
    for metric, label, unit, form in measures:
        lo, hi, change = end_values(EPS, metric)
        endpoints.add([label, unit, lo, hi, change],
                      [label, formats[form](float(lo)), formats[form](float(hi)), signed(change)])

    timings = (LEVEL, SAME, NEXT)
    corr = Table("readme_2_correlations.csv",
                 ["edmonton_outcome", "levels_r", "levels_years", "same_year_r", "same_year_pairs",
                  "following_year_r", "following_year_pairs"], [])
    for k, label in [("violent", "All violent crime"), ("nonviolent", "Nonviolent crime"),
                     ("robbery", "Robbery, a subset of violence")]:
        estimates = [correlation(EPS, k, t) for t in timings]
        counts = [pair[1] for pair in estimates]
        header = ["Edmonton outcome", f"Levels, {counts[0]} years", f"Changes in the same year, {counts[1]} pairs",
                  f"Spending change versus following year's rate change, {counts[2]} pairs"]
        if corr.header and corr.header != header:
            raise Mismatch("Edmonton outcomes do not have identical sample sizes for a shared header")
        corr.header = header
        corr.add([label] + [cell for pair in estimates for cell in pair],
                 [label] + [signed(r, 2, "") for r, _ in estimates])

    slow = Table("readme_3_slowdowns.csv", ["year", "following_year", "real_spending_per_resident_growth_pct",
                 "violent_rate_growth_pct", "following_year_violent_rate_growth_pct", "following_year_outcome"],
                 ["Year", "Real spending per resident", "Violent rate that year",
                  "Violent rate the following year", "What happened next"])
    labels = {"outright fall": "Fell", "flat next year": "Unchanged", "slower rise": "Still rose, more slowly",
              "same growth": "Rose at the same rate", "faster growth": "Rose more quickly"}
    selected = set()
    for yr in sorted(int(y) for s, y in panel if s == EPS):
        sx, this, nxt = pct(EPS, yr, "real_pc"), pct(EPS, yr, "violent_rate"), pct(EPS, yr + 1, "violent_rate")
        if not all(map(math.isfinite, (sx, this, nxt))) or this <= 0:
            continue
        selected.add(str(yr))
        row = episodes[str(yr),]
        raw = [row[k] for k in ("spending_growth_pct", "crime_growth_pct", "next_crime_growth_pct")]
        for v, observed in zip(raw, (sx, this, nxt)):
            close(v, observed, f"Episode {yr}")
        category = ("outright fall" if nxt < 0 else "flat next year" if abs(nxt) < 1e-10 else
                    "slower rise" if nxt < this - 1e-10 else "same growth" if abs(nxt-this) < 1e-10 else "faster growth")
        if row["next_outcome"] != category or row["next_year"] != str(yr + 1):
            raise Mismatch(f"Episode label or following year disagrees with rates for {yr}")
        slow.add([yr, yr + 1, *raw, labels[category]],
                 [yr, *[signed(v, 2) for v in raw], labels[category]])
    if selected != {y for (y,), r in episodes.items() if float(r["crime_growth_pct"]) > 0}:
        raise Mismatch("Eligible slowdown years differ between the matched panel and model output")

    geos = Table("readme_4_geographies.csv",
                 ["geography_and_spending_measure", "source_series", "from_year", "to_year",
                  "real_spending_per_resident_change_pct", "violent_rate_change_pct", "nonviolent_rate_change_pct",
                  "same_year_violent_r", "same_year_pairs", "following_year_violent_r", "following_year_pairs"],
                 ["Geography and spending measure", "2019–2025 real spending per resident", "2019–2025 violent rate",
                  "2019–2025 nonviolent rate", "Same-year / next-year violent-growth correlation"])
    geo_labels = [(EPS, "Edmonton, EPS gross operating expense"), ("Calgary CPS", "Calgary, CPS gross operating expense"),
                  ("Alberta provincial and local", "Alberta, consolidated provincial and local police-services expense"),
                  ("Alberta government contract program", "Alberta government, regular contract policing and oversight expense"),
                  ("Alberta municipal grant", "Alberta government, municipal policing grant payments only")]
    for series, label in geo_labels:
        changes = [end_values(series, k)[2] for k in ("real_pc", "violent_rate", "nonviolent_rate")]
        sr, sn = correlation(series, "violent", SAME)
        nr, nn = correlation(series, "violent", NEXT)
        geos.add([label, series, START, END, *changes, sr, sn, nr, nn],
                 [label, *map(signed, changes), f"{signed(sr, 2, '')} / {signed(nr, 2, '')}"])
    return [endpoints, corr, slow, geos]


def canonical(text):
    translation = str.maketrans({"−": "-", "–": "-", "‑": "-", "’": "'", "‘": "'"})
    return " ".join(unicodedata.normalize("NFKC", text).translate(translation)
                    .replace("**", "").replace("\\$", "$").split())


def markdown_tables(path):
    blocks, current = [], []
    for line in [*path.read_text(encoding="utf8").splitlines(), ""]:
        line = line.strip()
        if line.startswith("|") and line.endswith("|"):
            current.append([canonical(c) for c in line[1:-1].split("|")])
        elif current:
            if len(current) < 2 or len(current[1]) != len(current[0]) or not all(
                    re.fullmatch(r":?-{3,}:?", v) for v in current[1]):
                raise Mismatch(f"Malformed Markdown table starting with {current[0]}")
            blocks.append([current[0], *current[2:]])
            current = []
    return blocks


def compare(actual, expected, location):
    if len(actual) != len(expected):
        raise Mismatch(f"{location} has {len(actual)} rows, expected {len(expected)} including the header")
    for row, (got, want) in enumerate(zip(actual, expected), 1):
        if len(got) != len(want):
            raise Mismatch(f"{location}, row {row} has {len(got)} columns, expected {len(want)}")
        for col, (a, b) in enumerate(zip(got, want), 1):
            if a != b:
                raise Mismatch(f"{location}, row {row}, column {col}: found {a!r}, expected {b!r}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="check committed CSVs without writing")
    ap.add_argument("--readme", type=Path, default=ROOT / "README.md", help="Markdown report to check")
    args = ap.parse_args()
    tables = build()
    markdown = markdown_tables(args.readme)
    if len(markdown) != len(tables):
        raise Mismatch(f"{args.readme.name} contains {len(markdown)} tables, expected {len(tables)}")
    for no, (table, actual) in enumerate(zip(tables, markdown), 1):
        pretty = [[canonical(v) for v in row] for row in [table.header, *table.display]]
        compare(actual, pretty, f"{args.readme.name} table {no}")
    # Validate all Markdown cells before writing any file.
    for table in tables:
        path = OUTPUT / table.file
        if args.check:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                compare(list(csv.reader(stream)), [table.fields, *table.rows], path.name)
        else:
            with path.open("w", encoding="utf8", newline="") as stream:
                csv.writer(stream, lineterminator="\n").writerows([table.fields, *table.rows])
    action = "Checked" if args.check else "Wrote"
    print(f"{action} {len(tables)} CSVs. All {sum(len(t.rows) for t in tables)} report rows "
          "agree with the matched data and model outputs at the stated precision.")


if __name__ == "__main__":
    try:
        main()
    except (Mismatch, KeyError, FileNotFoundError) as exc:
        sys.exit(f"Table verification failed: {exc}")
