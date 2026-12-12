"""Validate the saved report, figure inventory, portable links and executed notebooks."""
from __future__ import annotations

import base64
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import nbformat
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FIGURES = [
    ("00-spending.png", "fig0_spending.csv"),
    ("01-edmonton-trends.png", "fig1_trends.csv"),
    ("02-violence-mix.png", "fig2_violence_mix.csv"),
    ("03-crime-after-budget-increases.png", "budget_and_crime_by_year.csv"),
    ("04-spending-and-violence.png", "fig3_pairs.csv"),
    ("05-slowdowns.png", "readme_3_slowdowns.csv"),
    ("06-city-comparison.png", "readme_4_geographies.csv"),
]
TABLES = ["readme_1_endpoints.csv", "readme_2_budget_declines.csv",
          "readme_3_slowdowns.csv", "readme_4_geographies.csv"]
NOTEBOOKS = {
    "01-source-cleaning.ipynb": [],
    "02-levels-and-offences.ipynb": [name for name, _ in FIGURES[:3]],
    "03-associations-and-slowdowns.ipynb": [name for name, _ in FIGURES[3:]],
}
LINK = re.compile(r"\]\(([^)\s]+)\)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def internal_links(document, body):
    count = 0
    for target in LINK.findall(body):
        url = urlsplit(target)
        if url.scheme or url.netloc or not url.path:
            continue
        route = (document.parent / unquote(url.path)).resolve()
        require(route.is_relative_to(ROOT) and route.exists(),
                f"Unresolved project link in {document.relative_to(ROOT)}: {target}")
        count += 1
    return count


def source_note(block, csv_file):
    targets = LINK.findall(block)
    require(f"output/tables/{csv_file}" in targets, f"Missing adjacent CSV link: {csv_file}")
    require(any(urlsplit(t).hostname == "doi.org" and urlsplit(t).path.startswith("/10.25318/")
                or (urlsplit(t).hostname or "").endswith(".statcan.gc.ca") for t in targets),
            f"Missing adjacent Statistics Canada source for {csv_file}")


def markdown_inventory(body):
    blocks = re.split(r"\n\s*\n", body.strip())
    images = [(i, m) for i, b in enumerate(blocks)
              if (m := re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)", b.strip()))]
    tables = [i for i, b in enumerate(blocks) if b.lstrip().startswith("|")]
    require((len(images), len(tables)) == (len(FIGURES), len(TABLES)),
            f"The README must include {len(FIGURES)} result figures and {len(TABLES)} tables.")
    for no, ((i, match), (name, data)) in enumerate(zip(images, FIGURES), 1):
        alt, src = match.groups()
        require(src == f"figures/{name}" and len(alt.split()) >= 6, f"Figure {no} path or alt text")
        caption = blocks[i + 1]
        require(re.match(rf"\*\*Figure {no}\. \S", caption), f"Missing adjacent Figure {no} caption")
        source_note(caption, data)
    for no, (i, data) in enumerate(zip(tables, TABLES), 1):
        require(re.match(rf"\*\*Table {no}\. \S", blocks[i - 1]),
                f"Missing adjacent Table {no} caption")
        source_note(blocks[i + 1], data)
    require(len(re.findall(r"^# ", body, re.M)) == 1, "Expected a single report title")
    headings = re.findall(r"^## (.+)$", body, re.M)
    for title in ("Abstract", "Executive summary", "How to read the numbers", "Sources and replication"):
        require(title in headings, f"Missing report section: {title}")
    questions = re.findall(r"^## (\d+)\. .+\?$", body, re.M)
    require(questions == [str(i) for i in range(1, len(FIGURES) + 1)],
            "Expected seven numbered research questions in order")
    return headings


def figure_files(root=ROOT):
    names = {name for name, _ in FIGURES}
    original_size = {}
    for folder, background in [(root / "figures", (13, 17, 23)), (root / "figures/print", (255, 255, 255))]:
        require({f.name for f in folder.glob("*.png")} == names, f"Unexpected figure inventory in {folder}")
        for name in sorted(names):
            with Image.open(folder / name) as im:
                im.load()
                require(im.format == "PNG" and im.width == 1280 and im.height >= 840, f"PNG or 2× size: {name}")
                if folder.name == "print":
                    require(im.size == original_size[name], f"Light and dark sizes differ: {name}")
                else:
                    original_size[name] = im.size
                rgba = im.convert("RGBA")
                require(rgba.getextrema()[3] == (255, 255), f"Transparent pixel: {folder.name}/{name}")
                require(rgba.getpixel((0, 0))[:3] == background, f"Wrong background: {folder.name}/{name}")
                require(len(set(rgba.resize((160, 100)).convert("RGB").getdata())) > 64,
                        f"Empty figure: {folder.name}/{name}")


class ReportHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings, self.links, self.images, self.dark_images = [], set(), [], []
        self.heading = None
        self.tables = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h2":
            self.heading = []
        elif tag == "a" and a.get("href"):
            self.links.add(a["href"])
        elif tag == "img":
            self.images.append(a.get("src"))
        elif tag == "source" and a.get("srcset"):
            self.dark_images.append(a["srcset"])
        elif tag == "table":
            self.tables += 1

    def handle_endtag(self, tag):
        if tag == "h2" and self.heading is not None:
            self.headings.append(" ".join("".join(self.heading).split()))
            self.heading = None

    def handle_data(self, data):
        if self.heading is not None:
            self.heading.append(data)


def notebooks():
    directory = ROOT / "notebooks"
    require({f.name for f in directory.glob("*.ipynb")} == NOTEBOOKS.keys(), "Unexpected notebook inventory")
    total = 0
    for name, expected_images in NOTEBOOKS.items():
        f = directory / name
        book = nbformat.read(f, as_version=4)
        nbformat.validate(book)
        cells = [c for c in book.cells if c.cell_type == "code"]
        require(bool(cells) and all(c.execution_count == i for i, c in enumerate(cells, 1)),
                f"Incomplete execution sequence: {name}")
        pictures = []
        for cell in book.cells:
            if cell.cell_type == "markdown":
                internal_links(f, cell.source)
            for out in cell.get("outputs", []):
                require(out.output_type != "error", f"Execution error: {name}")
                if "image/png" in out.get("data", {}):
                    alt = out.get("metadata", {}).get("image/png", {}).get("alt", "")
                    require(len(alt.split()) >= 6, f"Missing saved image description: {name}")
                    pictures.append(base64.b64decode(out.data["image/png"]))
        require(len(pictures) == len(expected_images), f"Missing or surplus notebook figures: {name}")
        for picture, figure in zip(pictures, expected_images):
            # The saved notebook and the saved README asset must agree within this checkout.
            require(picture == (ROOT / "figures" / figure).read_bytes(),
                    f"{name} contains a different saved figure from {figure}")
        total += len(cells)
    return total


def check():
    p = pd.read_csv(ROOT / "data/clean/matched_annual_panel.csv")
    a = pd.read_csv(ROOT / "output/tables/associations.csv")
    require(not p.duplicated(["series", "year"]).any() and len(p) == 108 and p.series.nunique() == 7,
            "Duplicated or incomplete annual panel")
    require(not p[["violent_rate", "nonviolent_rate", "robbery_rate"]].isna().any().any(),
            "Missing crime outcome")
    require(len(a) == 105 and not a.duplicated(["series", "outcome", "timing"]).any(),
            "Model timing inventory changed")
    y = p[p.series == "Edmonton EPS"].set_index("year")
    require(abs(100 * (y.loc[2025, "real_pc"] / y.loc[2019, "real_pc"] - 1) + 6.3) < .01
            and abs(100 * (y.loc[2025, "violent_rate"] / y.loc[2019, "violent_rate"] - 1) - 7.186) < .01,
            "Edmonton spending or crime endpoint changed")
    x = p[p.series == "Alberta government contract program"].set_index("year")
    require(x.loc[2019, "nominal_spending_cad"] == 265693000
            and x.loc[2025, "nominal_spending_cad"] == 403475000, "Provincial program actuals changed")
    r = a.query("series=='Alberta government contract program' and outcome=='violent' and timing=='next year'")
    require(len(r) == 1 and abs(r.pearson_r.iloc[0] + .24684) < .0001, "Provincial lag estimate changed")
    e = pd.read_csv(ROOT / "output/tables/growth_episodes.csv").query(
        "series=='Edmonton EPS' and outcome=='violent' and crime_growth_pct>0")
    require(sorted((g.slower.sum(), len(g)) for _, g in e.groupby("group")) == [(3, 3), (3, 3)],
            "One of the two observed groups of slowdowns changed")

    readme = (ROOT / "README.md").read_text(encoding="utf8")
    headings = markdown_inventory(readme)
    docs = [ROOT / name for name in ("README.md", "AGENTS.md", "docs/sources.md", "docs/reproduction.md",
                                    "docs/study-protocol.md", "data/clean/README.md")]
    docs += sorted((ROOT / "review").glob("*.md")) + sorted((ROOT / "docs").glob("*publication*.md"))
    links = sum(internal_links(doc, doc.read_text(encoding="utf8")) for doc in docs)
    figure_files()
    n_cells = notebooks()
    offline = ReportHTML()
    offline.feed((ROOT / "index.html").read_text(encoding="utf8"))
    require(offline.headings == headings and offline.tables == len(TABLES),
            "Offline HTML headings or tables differ from README")
    require(offline.images == [f"figures/print/{f}" for f, _ in FIGURES]
            and offline.dark_images == [f"figures/{f}" for f, _ in FIGURES],
            "Offline HTML figures differ from README inventory")
    require(set(LINK.findall(readme)) - {f"figures/{f}" for f, _ in FIGURES} <= offline.links,
            "A README reference is missing from the offline HTML")
    pdf = (ROOT / "output/edmonton-police-spending.pdf").read_bytes()
    require(pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF"), "Incomplete PDF")
    print(f"Checked {len(p)} annual rows, {len(a)} timing estimates, the two slowdown groups, "
          f"{links} document links, {len(FIGURES)} saved figures in 2 palettes and {n_cells} executed notebook cells.")


if __name__ == "__main__":
    check()
