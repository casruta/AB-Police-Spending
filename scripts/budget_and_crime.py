"""Compare EPS budgets and actual spending with crime, and calculate resource benchmarks."""
from pathlib import Path
import csv
from decimal import Decimal as D
from argparse import ArgumentParser

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    with (ROOT / path).open() as f:
        return list(csv.DictReader(f))

def edmonton_panel():
    return {int(r['year']): r for r in read('data/clean/matched_annual_panel.csv') if r['series']=='Edmonton EPS'}


def change_pct(before, after):
    return round(100 * (after / before - 1), 6)


def benchmarks():
    panel = edmonton_panel()
    staff = {int(r['year']): int(r['actual_officers']) for r in read('data/clean/context_staff.csv')
             if r['geography'] == 'Edmonton' and r['year'] in ('2019', '2025')}
    personnel = {int(r['year']): D(r['personnel_actual_cad']) for r in read('data/clean/spending_operating_details.csv')
                 if r['year'] in ('2024', '2025')}
    # Match both staffing and expenses to the same-year police-service population.
    pop_2019 = D(panel[2019]['population'])
    pop_2025 = D(panel[2025]['population'])
    officers_2019_rate = staff[2019] * 100000 / pop_2019
    officers_2025_rate = staff[2025] * 100000 / pop_2025
    equivalent_staff = staff[2019] * pop_2025 / pop_2019
    equivalent_expense = D(panel[2019]['real_pc']) * pop_2025
    actual = D(panel[2025]['gross_actual_cad'])
    expense_growth = actual - D(panel[2024]['gross_actual_cad'])
    personnel_growth = personnel[2025] - personnel[2024]
    return dict(
        officers_2019=staff[2019], officers_2025=staff[2025],
        officers_per_100k_2019=round(officers_2019_rate, 6),
        officers_per_100k_2025=round(officers_2025_rate, 6),
        officers_per_100k_change_pct=change_pct(officers_2019_rate, officers_2025_rate),
        officers_2025_at_2019_ratio=round(equivalent_staff, 6),
        additional_officers_nearest=round(equivalent_staff) - staff[2025],
        expense_2025_at_2019_real_pc_cad=round(equivalent_expense),
        additional_expense_cad=round(equivalent_expense - actual),
        gross_increase_2024_2025_cad=expense_growth,
        personnel_increase_2024_2025_cad=personnel_growth,
        personnel_share_of_increase_pct=round(100 * personnel_growth / expense_growth, 6),
    )


def make():
    panel = edmonton_panel()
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
        actual_before = D(panel[y-1]['real_pc'])
        actual_now = D(panel[y]['real_pc'])
        r.update(previous_real_actual_per_resident=actual_before,
                 real_actual_per_resident=actual_now,
                 real_actual_per_resident_rose=int(actual_now > actual_before),
                 budget_change_pct=change_pct(budget[y-1], budget[y]))
        before, current, following = r['violent_previous_rate'], r['violent_rate'], r['violent_next_rate']
        r['violent_same_change_pct'] = change_pct(before, current)
        r['violent_next_change_pct'] = change_pct(current, following) if following != '' else ''
        r['violent_net_change_pct'] = change_pct(before, following) if following != '' else ''
        rows.append(r)
    return rows

def totals(rows,indicator,outcome):
    eligible=[r for r in rows if r[indicator] and r[outcome+'_fell_next']!='']
    return (len(eligible),*(sum(r[outcome+'_fell_'+key] for r in eligible) for key in ['same','next','both']))


def increase_outcomes(rows, indicator):
    eligible = [r for r in rows if r[indicator] and r['violent_next_rate'] != '']
    count, same, following, both = totals(rows, indicator, 'violent')
    return dict(
        increase_indicator=indicator, increases_with_followup=count, fell_same=same,
        fell_next=following, fell_both=both, fell_at_least_once=same + following - both,
        finished_lower=sum(r['violent_next_rate'] < r['violent_previous_rate'] for r in eligible),
    )


def check_table(filename, rows, write):
    dest = ROOT / 'output/tables' / filename
    if write:
        with dest.open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    assert read(dest) == [{k: str(v) for k, v in row.items()} for row in rows], filename


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    rows = make()
    assert totals(rows,'budget_rose','violent')==(13,8,8,4)
    assert totals(rows,'real_budget_per_resident_rose','violent')==(9,6,7,4)
    assert totals(rows,'budget_rose','nonviolent')==(13,6,4,3)
    assert [r['year'] for r in rows if r['budget_rose'] and r['violent_fell_both']==1]==[2013,2019,2020,2024]
    outcomes = [increase_outcomes(rows, key) for key in ('budget_rose', 'real_actual_per_resident_rose')]
    assert totals(rows, 'real_actual_per_resident_rose', 'violent') == (10, 7, 6, 4)
    assert [(r['fell_at_least_once'], r['finished_lower']) for r in outcomes] == [(12, 7), (9, 6)]
    assert rows[-1]['violent_net_change_pct'] == rows[-1]['violent_next_change_pct'] == ''
    resources = benchmarks()
    assert resources['additional_officers_nearest'] == 219
    assert resources['additional_expense_cad'] == 40929823
    assert round(resources['personnel_share_of_increase_pct'], 1) == D('96.9')
    check_table('budget_and_crime_by_year.csv', rows, args.write)
    check_table('increase_outcomes.csv', outcomes, args.write)
    check_table('eps_benchmarks.csv', [resources], args.write)
    print('Verified EPS benchmarks and 15 annual comparisons, including 14 with a following year.')
