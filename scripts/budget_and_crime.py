"""Describe consecutive changes in EPS gross operating budgets and police-reported rates."""
from pathlib import Path
import csv
from decimal import Decimal as D
from argparse import ArgumentParser

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    with (ROOT / path).open() as f:
        return list(csv.DictReader(f))

def make():
    panel = {int(r['year']): r for r in read('data/clean/matched_annual_panel.csv') if r['series']=='Edmonton EPS'}
    budget = {int(r['year']): D(r['gross_budget_cad']) for r in read('data/clean/spending_operating_details.csv') if r['gross_budget_cad']}
    assert sorted(panel)==list(range(2010,2026)) and panel.keys()<=budget.keys()
    # Cross-check the adopted financial series against the separately stored source cells.
    for year in panel:
        cells = [r for r in read('data/raw/spending/eps_fiscal_cells.csv') if r['year']==str(year) and r['measure']=='gross' and r['status']=='budget' and r['source_id'] in ('cska2022','eps2022','eps2024','eps2025')]
        assert cells and all(D(r['original_text'].replace(',',''))*D(r['unit_multiplier'])==budget[year] for r in cells), year
    def real_budget(y):
        return budget[y]*D(panel[2025]['cpi'])/D(panel[y]['cpi'])/D(panel[y]['population'])
    rows = []
    for y in range(2011,2026):
        r = dict(year=y,previous_budget_cad=budget[y-1],budget_cad=budget[y],budget_rose=int(budget[y]>budget[y-1]),
                 previous_real_budget_per_resident=round(real_budget(y-1),6),real_budget_per_resident=round(real_budget(y),6),
                 real_budget_per_resident_rose=int(real_budget(y)>real_budget(y-1)))
        for outcome in ['violent','nonviolent']:
            rate=lambda yr:D(panel[yr][outcome+'_rate'])
            now=rate(y)<rate(y-1)
            later=(rate(y+1)<rate(y)) if y+1 in panel else None
            r.update({outcome+'_previous_rate':rate(y-1),outcome+'_rate':rate(y),outcome+'_next_rate':rate(y+1) if later is not None else '',
                      outcome+'_fell_same':int(now),outcome+'_fell_next':int(later) if later is not None else '',
                      outcome+'_fell_both':int(now and later) if later is not None else ''})
        rows.append(r)
    return rows

def totals(rows,indicator,outcome):
    eligible=[r for r in rows if r[indicator] and r[outcome+'_fell_next']!='']
    return (len(eligible),*(sum(r[outcome+'_fell_'+key] for r in eligible) for key in ['same','next','both']))
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--write',action='store_true');args=p.parse_args()
    rows=make();dest=ROOT/'output/tables/budget_and_crime_by_year.csv'
    if args.write:
        with dest.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    assert read(dest)==[{k:str(v) for k,v in row.items()} for row in rows]
    assert totals(rows,'budget_rose','violent')==(13,8,8,4)
    assert totals(rows,'real_budget_per_resident_rose','violent')==(9,6,7,4)
    assert totals(rows,'budget_rose','nonviolent')==(13,6,4,3)
    assert [r['year'] for r in rows if r['budget_rose'] and r['violent_fell_both']==1]==[2013,2019,2020,2024]
    print('Verified 15 budget comparisons, including 14 with a following year, and all year-by-year crime classifications.')
