#!/usr/bin/env python3
"""Build local-price and police-personnel series from archived Statistics Canada rows.

Run from any directory. The normal path requires no network. Use --fetch to
regenerate the small original-value extracts and complete metadata from the
specified Statistics Canada release. A revised upstream archive is never used
silently. Only the Python 3 standard library is required.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import urllib.parse
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, META = (ROOT / "data" / d for d in ("raw", "clean", "metadata"))
YEARS = range(2007, 2026)
SKIPPED_PAS = {2020: "survey cancelled", 2024: "no survey in biennial cycle"}
PRICES = {"v41695216": "Edmonton", "v41695222": "Calgary", "v41694625": "Alberta"}
CITIES = ("Edmonton", "Calgary")
STATISTICS = {
    "Population": "pas_published_population",
    "Total number of police officers": "actual_officers",
    "Police officers per 100,000 population": "published_officers_per_100k",
    "Authorized police officer strength": "authorized_positions",
    "Total number of civilian and other personnel": "civilian_other_personnel",
}
SOURCES = {
    "cpi": ("18100005", "9b52900a2fc26b7e11ac22d819b3164678fe9a2a5ff241c5db085816a5fe8e0a",
            "2026-01-19", "2026-01-19"),
    "staff": ("35100077", "5221a4be2ceea9692ead9c4dd121e9a33873d32e9ab90e1783b6f367fd724d57",
              "2026-05-21", "2026-08-05"),
}
FIELDS = list(STATISTICS.values())


def require(value, message):
    if not value:
        raise ValueError(message)


def original(name):
    return RAW / f"context_{name}_rows.csv"


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def url_for(pid):
    return f"https://www150.statcan.gc.ca/n1/tbl/csv/{pid}-eng.zip"


def relevant(row, name):
    if int(row["REF_DATE"]) not in YEARS: return False
    if name == "cpi":
        return row["VECTOR"] in PRICES
    return (row["GEO"] in [f"{c}, Alberta, municipal" for c in CITIES]
            and row["Statistics"] in STATISTICS)


def make_raw(name, local_zip_dir=None):
    pid, expected, released, archive_date = SOURCES[name]
    if local_zip_dir:
        body = (local_zip_dir / f"context_{name}_{pid}.zip").read_bytes()
    else:
        req = urllib.request.Request(url_for(pid), headers={"User-Agent": "Mozilla/5.0 (data reproducibility for public records)"})
        with urllib.request.urlopen(req, timeout=60) as res:
            body = res.read()
    hash_ = hashlib.sha256(body).hexdigest()
    require(hash_ == expected,
            f"{pid} has changed. The archived rows remain usable. Review the new release before replacing them.")
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        with z.open(f"{pid}.csv") as raw:
            rows = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
            write_csv(original(name), rows.fieldnames, (r for r in rows if relevant(r, name)))
        # Metadata retains dimension identifiers, units, footnotes, and correction records.
        metadata = META / f"context_{name}_cube_metadata.csv"
        metadata.write_bytes(z.read(f"{pid}_MetaData.csv"))
    return {
        "dataset": pid, "title_url": f"https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid={pid}01",
        "zip_url": url_for(pid), "table_release_date": released, "archive_version_date": archive_date,
        "study_access_date": "2026-12-10", "full_zip_sha256": hash_,
        "retained_rows_sha256": hashlib.sha256(original(name).read_bytes()).hexdigest(),
        "metadata_sha256": hashlib.sha256(metadata.read_bytes()).hexdigest(),
        "retained_columns": "all original fields, selected observations, CSV rows reserialized"
    }


def read(name):
    with original(name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def clean_cpi():
    data = {}
    for r in read("cpi"):
        require(r["Products and product groups"] == "All-items" and r["UOM"] == "2002=100"
                and r["SCALAR_FACTOR"] == "units" and not any(r[x] for x in ("STATUS", "SYMBOL", "TERMINATED")),
                "CPI series definition or status changed")
        m = PRICES[r["VECTOR"]]
        require(r["GEO"] == (m if m == "Alberta" else m + ", Alberta"), "CPI geography mismatch")
        y = int(r["REF_DATE"])
        require((m, y) not in data and float(r["VALUE"]) > 0, "invalid or duplicate price observation")
        data[m, y] = dict(year=y, geography=m, cpi_2002_100=r["VALUE"], vector=r["VECTOR"])
    require(set(data) == {(m, y) for m in PRICES.values() for y in YEARS}, "incomplete CPI")
    # Historical column, City Spring 2025 Outlook (revised), and realized Q4 2025 City report.
    ref = lambda y: float(data["Edmonton", y]["cpi_2002_100"])
    require((ref(2023), ref(2024)) == (162.9, 167.4), "Edmonton historical index benchmark")
    require(round(100 * (ref(2025) / ref(2024) - 1), 1) == 1.9, "Edmonton 2025 inflation benchmark")
    write_csv(CLEAN / "context_cpi.csv", ("year", "geography", "cpi_2002_100", "vector"),
              (data[m, y] for y in YEARS for m in PRICES.values()))


def clean_staff():
    data = {}
    for r in read("staff"):
        require(r["SCALAR_FACTOR"] == "units" and not any(r[x] for x in ("STATUS", "SYMBOL", "TERMINATED")),
                "staff data missing/flagged")
        k = STATISTICS[r["Statistics"]]
        require(r["UOM"] == ("Rate" if k == "published_officers_per_100k" else "Number"),
                "staff unit mismatch")
        city = r["GEO"].split(",")[0]
        y = int(r["REF_DATE"])
        require(city in CITIES and y not in SKIPPED_PAS, "unexpected PAS coverage")
        obs = data.setdefault((city, y), {})
        require(k not in obs and float(r["VALUE"]) > 0, "invalid or duplicate PAS record")
        obs[k] = r["VALUE"]
    require(set(data) == {(m, y) for m in CITIES for y in YEARS if y not in SKIPPED_PAS}, "unexplained gap")
    # Independent release of 2010 counts, Police Resources in Canada (2010), Table 9-9.
    for city, officers, authorized, other in (("Edmonton", "1628", "1568", "571"),
                                            ("Calgary", "1882", "1872", "665")):
        d = data[city, 2010]
        require((d["actual_officers"], d["authorized_positions"], d["civilian_other_personnel"]) ==
                (officers, authorized, other), "2010 personnel benchmark")
    require(data["Edmonton", 2025]["pas_published_population"] == "1190458", "Edmonton population benchmark")
    clean = []
    for y in YEARS:
        for m in CITIES:
            r = data.get((m, y), {})
            if r:
                require(set(r) == set(FIELDS), "incomplete personnel measures")
                ratio = 1e5 * int(r["actual_officers"]) / int(r["pas_published_population"])
                # Two published input counts are rounded FTEs. The rate is published to one decimal.
                max_rounding_error = .051 + 50_000 / int(r["pas_published_population"])
                require(abs(ratio - float(r["published_officers_per_100k"])) <= max_rounding_error,
                        f"inconsistent PAS rate for {m} {y}")
            clean.append(dict(year=y, geography=m, status=SKIPPED_PAS.get(y, "reported"), **r))
    write_csv(CLEAN / "context_staff.csv", ("year", "geography", *FIELDS, "status"), clean)



def verify_vector_api():
    # A second official transport checks the same underlying observations.
    records = {(r["VECTOR"][1:], int(r["REF_DATE"])):float(r["VALUE"])
               for source in SOURCES for r in read(source)}
    ids = sorted({v for v, y in records})
    endpoint = "https://www150.statcan.gc.ca/t1/wds/rest/getDataFromVectorByReferencePeriodRange"
    query = urllib.parse.urlencode({"vectorIds":",".join(f'"{v}"' for v in ids),
                                    "startRefPeriod":f"{min(YEARS)}-01-01",
                                    "endReferencePeriod":f"{max(YEARS)}-12-31"})
    url = f"{endpoint}?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (data reproducibility for public records)"})
    with urllib.request.urlopen(req, timeout=60) as res:
        body = res.read()
    data = {}
    for series in json.loads(body):
        require(series["status"] == "SUCCESS", "StatCan vector API status")
        s = series["object"]
        for obs in s["vectorDataPoint"]:
            k = str(s["vectorId"]), int(obs["refPer"][:4])
            require(k not in data and int(obs["statusCode"]) == 0, "duplicate or flagged WDS observation")
            data[k] = float(obs["value"])
    require(data == records, "WDS vector observations differ from the archived native-table observations")
    receipt = dict(checked_on="2026-12-10", vectors=len(ids), values_equal=len(records),
                   response_sha256=hashlib.sha256(body).hexdigest(), url=url,
                   note="The two delivery channels share underlying data.")
    # This receipt documents the original project verification. Future rechecks
    # print their result; they do not rewrite the date on the historical receipt.
    path = META / "context_api_verification.json"
    if not path.exists():
        from datetime import date
        receipt["checked_on"] = date.today().isoformat()
        path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"WDS cross-check: {len(records)} values from {len(ids)} vectors agree with the native CSV releases.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch", action="store_true", help="retrieve and verify original zips before filtering")
    p.add_argument("--zip-dir", type=Path, help="use already-downloaded official releases to regenerate extracts")
    p.add_argument("--verify-api", action="store_true", help="cross-check archived values via the separate StatCan vector endpoint")
    args = p.parse_args()
    for path in (RAW, CLEAN, META): path.mkdir(parents=True, exist_ok=True)
    manifest = META / "context_sources.json"
    if args.fetch or args.zip_dir:
        info = {name:make_raw(name, args.zip_dir) for name in SOURCES}
        manifest.write_text(json.dumps(info, indent=2) + "\n")
    info = json.loads(manifest.read_text())
    for name in SOURCES:
        require(hashlib.sha256(original(name).read_bytes()).hexdigest() == info[name]["retained_rows_sha256"],
                f"archived rows for {name} were modified")
        require(hashlib.sha256((META / f"context_{name}_cube_metadata.csv").read_bytes()).hexdigest() == info[name]["metadata_sha256"],
                f"archived metadata for {name} were modified")
    clean_cpi()
    clean_staff()
    if args.verify_api: verify_vector_api()
    print("CPI: 57 observations. PAS: 34 observations and 4 explicit gaps for two services.")


if __name__ == "__main__":
    main()
