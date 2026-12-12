"""Author or re-execute notebooks. Kernel override affects execution only, preserving portable metadata."""
from pathlib import Path
import argparse
import os
import subprocess
import sys
from contextlib import chdir
import nbformat
from nbclient import NotebookClient
R=Path(__file__).resolve().parents[1]
def md(s):return nbformat.v4.new_markdown_cell(s)
def code(s):return nbformat.v4.new_code_cell(s)
start="""from pathlib import Path
import sys
import subprocess
import os
import pandas as pd
from IPython.display import display, Image
root = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / "scripts/analyse.py").is_file())
sys.path.insert(0, str(root / "scripts"))
clean = root / "data/clean"
tables = root / "output/tables"
def run(name, *args):
    result = subprocess.run([sys.executable, str(root / "scripts" / name), *map(str, args)],
                            cwd=root, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    result.check_returncode()
def chart(name, description):
    display(Image(filename=str(root / "figures" / name), width=640, alt=description))"""
defs={
'01-source-cleaning':[
md("# 1 · From source records to clean annual data\n\nRebuild the analysis-ready tables from the archived official extracts. When originals are absent, the first rebuild retrieves about 303 MB for the crime tables and about 0.2 MB for provincial expenditure. Both downloads are checked against the archived source hashes. With the matching originals or extracts present, the rebuild works offline. The other notebooks read the supplied clean data and require no download."),
code(start),
code("""extracts = root / "data/raw/crime"
required = ("ucr_extract.csv.gz", "csi_extract.csv.gz", "ucr_table_metadata.csv", "csi_table_metadata.csv")
if any(not (extracts / name).is_file() for name in required):
    cache = Path(os.environ.get("EDM_RAW_CACHE", root / "work/source-cache"))
    print("Rebuilding the crime extracts. Download size is about 303 MB if the cache is empty.")
    run("fetch_crime.py", "--cache", cache)
else:
    print("Found the archived crime extracts and metadata. No crime download needed.")
if not (root / "data/raw/province/statcan_10100005_20261126.zip").is_file():
    print("Retrieving the provincial expenditure archive (about 0.2 MB).")
    run("ensure_source_files.py", "--province-only")
for s in ["clean_crime.py", "clean_context.py", "clean_spending.py", "clean_peer.py", "clean_province_spending.py", "clean_province_contract.py"]:
    run(s)
run("test_crime.py")"""),
md("### Coverage and accounting\n\nEPS operating expenses, consolidated provincial and local policing expense, and Alberta's ordinary contract-policing program cover different activities. The contract program is labelled by the start of its April–March fiscal year. The provincial crime series includes residents outside its direct service area. Calgary has one missing service-level gross expense, which remains missing in lag calculations."),
code("""ucr = pd.read_csv(clean / "crime_service_year.csv")
eps = pd.read_csv(clean / "spending_annual.csv")
calgary = pd.read_csv(clean / "peer_spending.csv")
ab = pd.read_csv(clean / "province_annual.csv")
contract = pd.read_csv(clean / "province_contract_actual.csv")
print(ucr.groupby("city").year.agg(["min","max","count"]).to_string())
print("Edmonton expense years", eps.year.min(), "to", eps.year.max())
print("Calgary service-level gross expense missing in", calgary.loc[calgary.gross_actual_cad.isna(),"year"].tolist())
print(ab.tail(3).to_string(index=False))
print(contract.loc[contract.year.isin([2010, 2019, 2025]), ["year","provincial_contract_policing_actual_cad"]].to_string(index=False))"""),
md("### Validate the two outcome groups\n\nRobbery is a subset of violence. Nonviolent rates in this project exclude traffic, drugs and other federal statutes. The rate denominator can be inferred within tight integer bounds from the source's printed counts and rates."),
code("""assert not ucr.duplicated(["city","year"]).any()
assert ((ucr.total_count - ucr.violent_count) == (ucr.property_count + ucr.other_count)).all()
assert (ucr.robbery_count <= ucr.violent_count).all()
print(ucr.groupby("city").apply(lambda t: (t.population_high-t.population_low).max(),include_groups=False).rename("largest population interval, persons").to_string())""")],
'02-levels-and-offences':[
md("# 2 · Trends and the composition of violent crime\n\nFollow actual expenditure through inflation and population adjustment. Compare EPS service residents with police-reported incidents under a single Statistics Canada vintage."),
code(start),
code("""from analyse import main, BASE
from figures import render
panel, associations, changes, episodes, sensitivity = main()
render()
ed = panel[panel.series == BASE].set_index("year")
display(ed.loc[[2010,2019,2025], ["gross_actual_cad","cpi","population","real_pc","violent_rate","nonviolent_rate"]].round(2))"""),
md("### Counts and rates can move at different speeds"),
code("""compare = changes[(changes.series==BASE) & (changes.from_year==2019) & (changes.to_year==2025)]
print(compare[["metric","start","end","percent_change"]].round(2).to_string(index=False))"""),
md("### Additive change within the violent total\n\nRates are per 100,000 residents. Summing the 23 disjoint source categories in counts reproduces each annual total. Small rounding differences apply to the published rates."),
code("""viol = pd.read_csv(clean / "crime_violent_composition.csv")
x = viol[viol.city.eq("Edmonton") & viol.year.isin([2019,2025])].pivot(index="violation",columns="year",values="rate_per_100k")
x["change"] = x[2025] - x[2019]
print(x.sort_values("change",ascending=False).round(2).to_string())"""),
md("### Figures and their data\n\nThe lines compare crime rates and spending with their 2019 levels. By 2025, violent crime was higher, while real spending per resident and nonviolent crime were lower. The bars show that level 1 and level 2 assaults made the largest positive contributions among the individually named offences. Download the [trend data](../output/tables/fig1_trends.csv) and [offence data](../output/tables/fig2_violence_mix.csv)."),
code("""chart("00-spending.png", "Spending increased overall but fell per resident after inflation, as did the number of officers per resident.")
chart("01-edmonton-trends.png", "Percentage changes since 2019 show Edmonton’s violent crime, nonviolent crime and real police spending per person from 2010 through 2025.")
chart("02-violence-mix.png", "Rate changes by offence group show which categories contributed to the 2019–2025 change in Edmonton’s total violent crime.")""")],
'03-associations-and-slowdowns':[
md("# 3 · Does spending growth precede a change in violence?\n\nOverall violent crime is the primary outcome. Nonviolent crime is the parallel comparison. Robbery is one example within violent crime. Calculations are descriptive."),
code(start),
code("""from analyse import main, BASE
from trajectory_checks import main as additional
p, a, d, e, s = main()
additional()
rows = a[(a.series==BASE)&(a.outcome=="violent")]
print(rows[["timing","n","pearson_r","spearman_rho","slope_per1pct","hc3_lo_per1pct","hc3_hi_per1pct"]].round(3).to_string(index=False))"""),
md("The HC3 limits in the preceding table are 95% model-based intervals for the slope, expressed for a 1% difference in the spending growth factor. The level correlation and acceleration use different units. A zero slope is compatible with a range of next-year changes."),
code("""rising = e[(e.series==BASE) & (e.outcome=="violent") & (e.crime_growth_pct>0)]
print(rising[["year","spending_growth_pct","crime_growth_pct","next_crime_growth_pct","group","next_outcome"]].round(2).to_string(index=False))
print(pd.read_csv(tables/"prior_rising_crime.csv").query("series == @BASE and outcome == 'violent'").round(2).to_string(index=False))"""),
md("### Check major assumptions\n\nDrop entire raw years before forming differences for the pandemic test. Compare with a province-wide price index and trace the 2022 paired observation. Calgary's missing annual expense cannot be bridged."),
code("""print(s.query("series==@BASE and outcome=='violent' and variant in ['omit pandemic','province CPI','before 2020']").loc[:,["variant","timing","n","pearson_r"]].round(3).to_string(index=False))
print(a.query("outcome=='violent' and timing in ['same year','next year']").loc[:,["series","timing","n","pearson_r","spearman_rho"]].round(3).to_string(index=False))
print(pd.read_csv(tables/"omitted_years.csv").query("series==@BASE and outcome=='violent'").groupby("timing").pearson_r.agg(["min","max"]).round(3).to_string())"""),
md("### Violent crime after a budget increase\n\nEach row compares the violent-crime rate before a budget increase with the rate in the budget year and the year after it. The net change compares the final rate with the starting rate. The first year is the budget year. [Year-by-year observations](../output/tables/budget_and_crime_by_year.csv)."),
code("""run("budget_and_crime.py", "--write")
display(pd.read_csv(tables / "increase_outcomes.csv"))
from figures import render
render()
chart("03-crime-after-budget-increases.png", "The violent-crime rate fell in both years after four of thirteen Edmonton police budget increases.")"""),
md("### Timing, slowdowns and comparison cities\n\nEach dot represents a spending year. The following-year comparison ends in 2024. Check the [annual pairs](../output/tables/fig3_pairs.csv), [six episodes](../output/tables/readme_3_slowdowns.csv) and [city figures](../output/tables/readme_4_geographies.csv)."),
code("""chart("04-spending-and-violence.png", "The same-year association weakens without 2022. The following-year relationship is nearly flat.")
chart("05-slowdowns.png", "The rate fell in two of three cases in each spending group.")
chart("06-city-comparison.png", "Real spending per resident fell in both cities while their violent-crime rates diverged.")"""),
md("### Attribution\n\nNo untreated comparison, spending cut-off or quasi-random rollout suitable for a citywide spending effect was established. See the report's identification assessment. The notebook estimates no number of crimes caused or prevented.")]
}
def execute_in_process(nb):
    """Execute with a real IPython kernel via its in-memory Jupyter channels."""
    from ipykernel.inprocess.manager import InProcessKernelManager
    km = InProcessKernelManager()
    km.start_kernel()
    kc = km.client()
    kc.start_channels()
    try:
        with chdir(R):
            for cell in nb.cells:
                if cell.cell_type != "code":
                    continue
                msg_id = kc.execute(cell.source, silent=False, store_history=True)
                reply = kc.get_shell_msg(timeout=180)
                if reply["parent_header"].get("msg_id") != msg_id:
                    raise RuntimeError("Unexpected execution reply")
                cell.execution_count = reply["content"]["execution_count"]
                while True:
                    msg = kc.get_iopub_msg(timeout=180)
                    kind = msg["msg_type"]
                    parent = msg["parent_header"].get("msg_id")
                    # InProcessKernel may omit the parent ID for stdout/stderr.
                    if parent not in (msg_id, None):
                        continue
                    if kind == "status" and msg["content"]["execution_state"] == "idle":
                        break
                    if kind in ("display_data", "execute_result", "stream", "error"):
                        cell.outputs.append(nbformat.v4.output_from_msg(msg))
                if reply["content"]["status"] != "ok":
                    raise RuntimeError("Notebook cell failed:\n" + "\n".join(reply["content"].get("traceback", [])))
    finally:
        kc.stop_channels()
        km.shutdown_kernel()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kernel", default=os.getenv("EDM_KERNEL", "python3"),
                    help="Name of the installed Jupyter kernel for regular execution.")
    ap.add_argument("--no-execute", action="store_true", help="Write notebooks without cell outputs.")
    ap.add_argument("--in-process", action="store_true",
                    help="Execute with this Python interpreter and an in-process Jupyter kernel when local ZeroMQ sockets are unavailable.")
    ap.add_argument("--only", choices=list(defs), help="Build one of the three notebooks.")
    args = ap.parse_args()
    if args.in_process and not args.no_execute and not args.only:
        # Spawn a fresh interpreter for each notebook. No namespace, imports,
        # Matplotlib state, or IPython execution counts cross notebook boundaries.
        for name in defs:
            subprocess.run([sys.executable, __file__, "--in-process", "--only", name],
                           cwd=R, check=True)
        return
    (R / "notebooks").mkdir(exist_ok=True)
    for fn, cells in defs.items():
        if args.only and fn != args.only:
            continue
        nb = nbformat.v4.new_notebook(cells=cells, metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
        })
        for i, c in enumerate(nb.cells):
            c.id = f"cell-{i:02d}"
        if not args.no_execute:
            if args.in_process:
                execute_in_process(nb)
            else:
                # Rebuilding the optional full crime archive requires streaming
                # roughly 303 MB of compressed data before running the tests.
                timeout = 1800 if fn == "01-source-cleaning" else 300
                NotebookClient(nb, timeout=timeout, kernel_name=args.kernel,
                               resources={"metadata": {"path": str(R)}}).execute()
        nbformat.validate(nb)
        path = R / "notebooks" / (fn + ".ipynb")
        nbformat.write(nb, path)
        print(f"Wrote {path.relative_to(R)}", flush=True)


if __name__ == "__main__":
    main()
