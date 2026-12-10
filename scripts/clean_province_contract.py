"""Rebuild regular voted Alberta contract-policing expenses and track the named contingency separately."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/province_contract"
CLEAN = ROOT / "data/clean"
META = ROOT / "data/metadata/province_contract_sources.json"
LABEL = "Contract Policing and Policing Oversight"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def parse_money(cell):
    if cell == "-":
        return 0
    require(bool(re.fullmatch(r"(?:\d{1,3}(?:,\d{3})*|\d+)|\((?:\d{1,3}(?:,\d{3})*|\d+)\)", cell)), f"Unrecognized money cell {cell}")
    return (-1 if cell.startswith("(") else 1) * int(cell.strip("()").replace(",", ""))


def write_table(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def source_check(entry, raw_rows):
    url = entry["original_pdf_url"]
    request = Request(url, headers={"User-Agent": "Police spending research replication 1.0"})
    with urlopen(request, timeout=120) as response:
        data = response.read()
    require(len(data) == entry["file_bytes"], f"Publisher changed file size: {url}")
    require(hashlib.sha256(data).hexdigest() == entry["original_pdf_sha256"], f"Publisher PDF changed: {url}")
    if shutil.which("pdftotext"):
        with tempfile.TemporaryDirectory() as folder:
            native = Path(folder) / "source.pdf"
            native.write_bytes(data)
            for row in raw_rows:
                if row["transcription_method"] == "native PDF text":
                    page = row["source_pdf_page"]
                    txt = subprocess.check_output(["pdftotext","-f",page,"-l",page,"-layout",str(native),"-"]).decode()
                    lines = {" ".join(t.split()) for t in txt.splitlines()}
                    require(row["source_row_text"] in lines, f"Printed table row no longer matches: {url}#{page}")
    return entry["year"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-online", action="store_true", help="verify 16 original ministry PDF hashes/lengths; check native text rows if pdftotext is installed")
    args = parser.parse_args()
    meta = json.loads(META.read_text(encoding="utf-8"))
    entries = {r["year"]: r for r in meta["annual_reports"]}
    require(list(entries) == list(range(2010, 2026)), "Fiscal-year coverage changed")
    require(digest(RAW/"source_cells.csv") == meta["source_cell_table_sha256"], "Raw source-cell snapshot changed")
    with (RAW/"source_cells.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    index = {(int(r["year"]),r["vote"]):r for r in rows}
    require(len(index) == len(rows) == 17, "Expect 16 ordinary rows plus a separately identified contingency")
    require(set(index) == {(y, "regular") for y in entries} | {(2021, "named_contingency")}, "Unexpected fiscal year or vote category")
    regular, exceptional = [], []
    for yr, src in entries.items():
        for evidence in src["page_refs"]:
            typ = evidence["type"]
            r = index[yr, typ]
            page = int(r["source_pdf_page"])
            require(page == evidence["pdf_page_one_based"], f"Incorrect page {yr}")
            require(digest(ROOT/evidence["source_cell_image"]) == evidence["source_cell_sha256"], f"Archived crop changed {yr}/{typ}")
            require(r["source_row_text"].startswith(r["program_code"]+" "+LABEL+" "),f"Program mismatch {yr}")
            adj, actual, variance = map(parse_money, r["source_row_text"].split()[-3:])
            check = [int(r[k]) for k in ("adjusted_budget_thousand_cad","actual_thousand_cad","reported_signed_variance_thousand_cad")]
            require(check == [adj,actual,variance], f"Source cells do not match typed fields {yr}/{typ}")
            expected = (adj-actual) if yr < 2020 else (actual-adj)
            require(expected == variance, f"Budget-to-actual signed variance does not cross-foot {yr}/{typ}")
            if typ == "regular":
                regular.append(dict(year=yr,provincial_contract_policing_actual_cad=actual*1000,program_code=r["program_code"],source_pdf_page=page))
            else:
                base = int(index[yr, "regular"]["actual_thousand_cad"])
                exceptional.append(dict(year=yr,named_contingency_actual_cad=actual*1000,regular_plus_named_contingency_cad=(actual+base)*1000,source_pdf_page=page))
    if args.verify_online:
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs = [pool.submit(source_check, entry, [row for row in rows if int(row["year"])==year]) for year,entry in entries.items()]
            verified = sorted(job.result() for job in jobs)
        require(verified == sorted(entries), "Missing remote year")
    CLEAN.mkdir(parents=True, exist_ok=True)
    write_table(CLEAN/"province_contract_actual.csv", list(regular[0]), regular)
    write_table(CLEAN/"province_contract_contingency.csv", list(exceptional[0]), exceptional)
    mode = " Verified all 16 originals online." if args.verify_online else ""
    print(f"Verified {len(regular)} regular votes, one named contingency, 17 image checksums and 17 signed budget variances.{mode}")


if __name__ == "__main__":
    main()
