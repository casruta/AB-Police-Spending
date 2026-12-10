#!/usr/bin/env python3
"""Rebuild Edmonton police spending and the Alberta standardized comparator from bundled official-source extracts. Standard library only."""
import csv
from collections import defaultdict
from pathlib import Path
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/spending'; CLEAN=ROOT/'data/clean'
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,list(rows[0]),lineterminator='\n');out.writeheader();out.writerows(rows)
def dollars(row):
    val=row['original_text'].replace('$','').replace(',','').replace(' ','')
    paren=val.startswith('(')
    if paren:assert val.endswith(')');val=val[1:-1]
    n=int(Decimal(val)*Decimal(row['unit_multiplier']))
    return -n if paren and row['absolute_expense_convention']=='0' else n
def clean():
    xs={};index=read(RAW/'eps_fiscal_cells.csv'); sourceids={r['source_id'] for r in read(ROOT/'data/metadata/spending/eps_manifest.csv')}
    for r in index:
        k=(r['source_id'],int(r['year']),r['measure'],r['status'])
        assert k not in xs and k[0] in sourceids and r['unit_multiplier'] in ('1','1000')
        xs[k]=dollars(r)
    gross_source=lambda y: ('auditor2012' if y<=2009 else 'cska2022' if y<=2020 else 'eps2022' if y<=2022 else 'eps2024' if y==2023 else 'eps2025')
    vals=[];details=[];check=[]
    for y in range(2007,2026):
        s=gross_source(y);gross=xs[s,y,'gross','actual']
        vals.append(dict(year=y,gross_actual_cad=gross,gross_source_id=s))
        # Use the same source wherever available. Year-end financials fill some ancillary fields in 2019–20.
        r={'year':y,'main_gross_source_id':s}
        for field,status,col in [('gross','budget','gross_budget_cad'),('net_levy','budget','municipal_net_requirement_budget_cad'),('net_levy','actual','net_tax_levy_actual_cad'),('grants','actual','provincial_grants_actual_cad'),('personnel','actual','personnel_actual_cad'),('revenue','actual','total_revenue_actual_cad')]:
            src=s
            if (src,y,field,status) not in xs and y in (2019,2020) and ('epc'+str(y)+'q4',y,field,status) in xs: src='epc'+str(y)+'q4'
            r[col]=xs.get((src,y,field,status),'')
            if field=='gross' or status=='budget':continue
            r[col.replace('_cad','_source_id')]=src if r[col]!='' else ''
        for field in ['salary_benefits','internal_overtime','external_overtime']:
            r[field+'_actual_cad']=xs.get(('eps2025variance',y,field,'actual'),'')
        if r['salary_benefits_actual_cad']!='':
            r['personnel_components_source_id']='eps2025variance'
            assert sum(r[f+'_actual_cad'] for f in ('salary_benefits','internal_overtime','external_overtime'))==r['personnel_actual_cad']
        else:r['personnel_components_source_id']=''
        details.append(r)
        for (other,yy,measure,status),val in xs.items():
            if yy==y and measure=='gross' and status=='actual' and s!=other:
                check.append(dict(year=y,primary_source_id=s,other_source_id=other,primary_gross_cad=gross,other_gross_cad=val,difference_cad=val-gross,difference_pct=round(100*(val/gross-1),5)))
    assert list(range(2007,2026))==[r['year'] for r in vals] and all(v['gross_actual_cad']>0 for v in vals)
    # Same-vintage EPS financial identities. EPS 2023 gross less revenue and printed preadjustment differ by CAD 1k due to published rounding.
    for s,y in [(s,y) for s in ('eps2022','eps2022alt','eps2024','eps2024pdf','eps2025') for y in range(2021,2026) if (s,y,'gross','actual') in xs]:
        for st in ('actual','budget'):
            gross=xs[s,y,'gross',st];rev=xs[s,y,'revenue',st]
            assert abs(gross-rev-xs[s,y,'before_adj',st])<=1000
            if (s,y,'nonpersonnel',st) in xs:assert abs(gross-xs[s,y,'nonpersonnel',st]-xs[s,y,'personnel',st])<=1000
        if (s,y,'reserve','actual') in xs:assert abs(xs[s,y,'before_adj','actual']+xs[s,y,'reserve','actual']-xs[s,y,'net_levy','actual'])<=1000
    # Every same-document mirror checked across reported fiscal quantities.
    for a,b in [('eps2022','eps2022alt'),('eps2024','eps2024pdf'),('eps2024','eps2025')]:
        keys={(y,k,t) for s,y,k,t in xs if s==a}&{(y,k,t) for s,y,k,t in xs if s==b}
        assert len(keys)>=6 and all(xs[a,*key]==xs[b,*key] for key in keys)
    write(CLEAN/'spending_annual.csv',vals);write(CLEAN/'spending_operating_details.csv',details);write(CLEAN/'spending_reconciliations.csv',check)
    hist=[]
    for y in range(1999,2007):
        if y<=2004:
            src='gov2005';eps=xs[src,y,'historical_eps','actual'];epc=xs[src,y,'historical_commission','actual'];whole=xs[src,y,'historical_program','actual']
            assert eps+epc==whole
            if y in range(2001,2005):assert abs(whole-xs['council2006',y,'historical_program','actual'])<=1000
            source_note='Police Service and Commission reported separately'
        elif y==2005:
            src='council2006';whole=xs[src,y,'historical_program','actual'];epc=xs[src,y,'historical_commission','actual'];eps=whole-epc
            source_note='Service calculated as total including grants minus Commission'
        else:
            src='budget2008';eps='';epc='';whole=''
            source_note='Police Service summary value; Commission scope not separable from this source'
        hist.append(dict(year=y,service_excluding_commission_cad=eps,commission_cad=epc,program_including_commission_cad=whole,source_summary_scope_uncertain_cad=xs.get(('budget2008',y,'historical_summary','actual'),''),source_id=src,scope_note=source_note))
    write(CLEAN/'spending_archival.csv',hist)
    cells=read(RAW/'fir_cells.csv');rows=defaultdict(dict)
    for r in cells:
        k=(int(r['year']),r['municipality']);field=r['measure']+'_cad'
        assert r['unit']=='CAD' and field not in rows[k] and r['original_header']=='Police'
        rows[k][field]=int(Decimal(r['original_value']))
    assert set(rows)=={(y,m) for y in range(2009,2026) for m in ('EDMONTON','CALGARY')}
    fir=[]
    for (y,m),v in sorted(rows.items()):
        e,rv,am=[v[k] for k in ('police_expense_cad','police_revenue_cad','police_amortization_cad')]
        assert 0<rv<e and 0<=am<e
        fir.append(dict(year=y,municipality=m.title(),consolidated_police_expense_cad=e,police_function_revenue_cad=rv,police_amortization_cad=am))
    # City of Edmonton 2025 Financial Annual Report, p. 64, Protective Services / Police.
    assert rows[2025,'EDMONTON']['police_expense_cad']==631478000 and rows[2024,'EDMONTON']['police_expense_cad']==587580000
    write(CLEAN/'spending_fir_comparator.csv',fir)
    print(f'Validated {len(vals)} EPS operating years, {len(hist)} historical records, {len(check)} comparisons and {len(fir)} FIR city-years.')
if __name__=='__main__': clean()
