"""Independent check of headline tables from source extracts using the Python standard library."""
import csv
import gzip
import io
import math
import statistics as st
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def table(path):
    with (ROOT/path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def approx(a,b,tol=2e-7):
    if not math.isclose(float(a),float(b),abs_tol=tol,rel_tol=2e-9):raise AssertionError((a,b))
def t975(v):
    def cdf(x):
        ang=math.atan(x/math.sqrt(v)); sine=math.sin(ang); cosine=math.cos(ang)
        integ=[ang,sine]
        for m in range(2,v):
            integ.append((sine*cosine**(m-1)+(m-1)*integ[m-2])/m)
        return .5+math.exp(math.lgamma((v+1)/2)-math.lgamma(v/2))/math.sqrt(math.pi)*integ[v-1]
    lo,hi=0.,13.
    for _ in range(60):
        mid=(lo+hi)/2
        if cdf(mid)<.975:lo=mid
        else:hi=mid
    return (lo+hi)/2
def model(x,y):
    n=len(x); xb, yb=st.mean(x), st.mean(y); u=[xx-xb for xx in x]
    s=sum(q*q for q in u); b=sum(q*(yy-yb) for q,yy in zip(u,y))/s
    residual=[yy-yb-b*q for q,yy in zip(u,y)]
    se=math.sqrt(sum((q*e/(1-1/n-q*q/s))**2 for q,e in zip(u,residual)))/s
    crit=t975(n-2)
    return {'n':n,'pearson_r':st.correlation(x,y),'slope':b,'hc3_lo':b-crit*se,'hc3_hi':b+crit*se}
def relat(curr,prev):return (curr/prev-1)*100
def labels(growth,next_g):
    return 'outright fall' if next_g<0 else 'flat next year' if next_g==0 else 'slower rise' if next_g<growth else 'same growth' if next_g==growth else 'faster growth'
def main():
    city='Edmonton, Alberta, municipal [48033]'; pair=defaultdict(dict)
    with gzip.open(ROOT/'data/raw/crime/ucr_extract.csv.gz','rt',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            y=int(r['REF_DATE'])
            if r['GEO']!=city or not 2010<=y<=2025 or r['VALUE']=='':continue
            code=int(r['Violations'].rsplit('[',1)[1][:-1])
            pair[y,code][r['UOM']]=float(r['VALUE'])
    vals={}
    for y in range(2010,2026):
        okay={n for n in range(math.floor(pair[y,0]['Number']*1e5/pair[y,0]['Rate'])-2,math.ceil(pair[y,0]['Number']*1e5/pair[y,0]['Rate'])+3)}
        for (yr,_),i in pair.items():
            if yr==y:okay={z for z in okay if abs(i['Number']*1e5/z-i['Rate'])<=.00500001}
        assert len(okay)==1,(y,okay)
        pop=next(iter(okay)); vals[y]={'pop':pop,'violent':pair[y,100]['Rate'],'robbery':pair[y,160]['Rate'],'property':pair[y,200]['Rate'],'other':pair[y,300]['Rate'],'nonviolent':round(100000*(pair[y,50]['Number']-pair[y,100]['Number'])/pop,2)}
    city_cpi={int(r['REF_DATE']):float(r['VALUE']) for r in table('data/raw/context_cpi_rows.csv') if r['GEO']=='Edmonton, Alberta'}
    alternate={}
    for r in table('data/raw/spending/eps_fiscal_cells.csv'):
        y=int(r['year'])
        if y<2010 or r['measure']!='gross' or r['status']!='actual':continue
        s=r['source_id']
        requested='cska2022' if y<=2020 else 'eps2022' if y<=2022 else 'eps2024' if y==2023 else 'eps2025'
        money=int(r['original_text'].strip('()').replace(',',''))*int(r['unit_multiplier'])
        if s==requested:vals[y]['cash']=money
        elif s in ['epc2019q4','epc2020q4']:alternate[y]=money
    for y,v in vals.items():v['rpc']=v['cash']*city_cpi[2025]/city_cpi[y]/v['pop']
    check={(r['outcome'],r['timing']):r for r in table('output/tables/associations.csv') if r['series']=='Edmonton EPS'}
    for a,b in ((2010,2025),(2019,2025)):
        actual=relat(vals[b]['rpc'],vals[a]['rpc'])
        out=next(r for r in table('output/tables/period_changes.csv') if r['series']=='Edmonton EPS' and int(r['from_year'])==a and int(r['to_year'])==b and r['metric']=='real_pc')
        approx(actual,out['percent_change']); print('EPS real per capita',a,b,*(round(vals[z]['rpc'],4) for z in (a,b)),'percent change',round(actual,5))
    def diff(k,y):return math.log(vals[y][k]/vals[y-1][k])
    def geo(v):return 100*math.expm1(v*math.log1p(.01))
    for k in ('violent','nonviolent','robbery'):
        for label,lag in [('same year',0),('next year',1)]:
            years=list(range(2011,2026-lag));x=[diff('rpc',y) for y in years];z=[diff(k,y+lag) for y in years]
            m=model(x,z)
            for key,v in m.items():approx(v,check[k,label][key])
            for key in ('slope','hc3_lo','hc3_hi'):approx(geo(m[key]),check[k,label][key+'_per1pct'])
            print(k,label,m['n'],round(m['pearson_r'],5),'slope/95% HC3 transformed per 1% increase',*(round(geo(m[key]),5) for key in ('slope','hc3_lo','hc3_hi')))
        groups=defaultdict(list)
        for y in range(2011,2025):
            gx=relat(vals[y]['rpc'],vals[y-1]['rpc']);today=relat(vals[y][k],vals[y-1][k]);nxt=relat(vals[y+1][k],vals[y][k])
            kind=('both rose' if gx>0 else 'crime rose, spending did not') if today>0 else 'crime did not rise'
            group=groups[kind];group.append((y,labels(today,nxt),nxt<today))
            expected=next(r for r in table('output/tables/growth_episodes.csv') if r['series']=='Edmonton EPS' and int(r['year'])==y and r['outcome']==k)
            assert (kind,labels(today,nxt),str(nxt<today))==(expected['group'],expected['next_outcome'],expected['slower'])
        print('episodes',k,[(g,len(items),sum(i[2] for i in items),dict(Counter(i[1] for i in items))) for g,items in groups.items()])
    for lag in (0,1):
        yes=list(range(2011,2026-lag))
        alt={y:alternate.get(y,v['cash'])*city_cpi[2025]/city_cpi[y]/v['pop'] for y,v in vals.items()}
        ranks=[st.correlation([diff('rpc',t) for t in yes if k not in {t-1,t,t+lag-1,t+lag}],[diff('violent',t+lag) for t in yes if k not in {t-1,t,t+lag-1,t+lag}]) for k in range(2010,2026)]
        print('violent lag',lag,'leave one raw year range',round(min(ranks),5),round(max(ranks),5),'Q4 alternate 2019/20',round(st.correlation([math.log(alt[t]/alt[t-1]) for t in yes],[diff('violent',t+lag) for t in yes]),5))
    dprop=vals[2025]['property']-vals[2019]['property']; dn=vals[2025]['nonviolent']-vals[2019]['nonviolent']; do=vals[2025]['other']-vals[2019]['other']
    approx(dprop+do,dn)
    print('Property component of change in 2019–25 nonviolent rate',dprop,do,dn,100*dprop/dn)
    for beg,end in ((2017,2019),(2023,2025)):
        homicide=sum(pair[y,110]['Number'] for y in range(beg,end+1))
        person_years=sum(vals[y]['pop'] for y in range(beg,end+1))
        print('Pooled homicide',beg,end,int(homicide),person_years,round(homicide*100000/person_years,4))
    # Compare figure data with independently constructed exposure/outcome data.
    for r in table('output/tables/fig1_trends.csv'):
        y=int(r['year'])
        for a,b in [('real_pc','rpc'),('violent_rate','violent'),('nonviolent_rate','nonviolent')]:
            approx(r[a],100*vals[y][b]/vals[2019][b])
    for r in table('output/tables/fig3_pairs.csv'):
        y=int(r['end_year_spending']);approx(r['spending_log_change_100'],100*diff('rpc',y))
        approx(r['same_year_violent_log_change_100'],100*diff('violent',y))
        if y<2025:approx(r['next_year_violent_log_change_100'],100*diff('violent',y+1))
    bars=table('output/tables/fig2_violence_mix.csv')
    approx(sum(float(b['change']) for b in bars),vals[2025]['violent']-vals[2019]['violent'])
    # Directly verify the province's functional expenses and labelled cash grants.
    with zipfile.ZipFile(ROOT/'data/raw/province/statcan_10100005_20261126.zip') as z:
        with io.TextIOWrapper(z.open('10100005.csv'),encoding='utf-8-sig') as f:
            prov={int(r['REF_DATE']):int(r['VALUE'])*1000000 for r in csv.DictReader(f) if r['GEO']=='Alberta' and r['Public sector components']=='Consolidated provincial-territorial and local governments' and r['Canadian Classification of Functions of Government (CCOFOG)']=='Police services [7031]' and r['SCALAR_FACTOR']=='millions'}
    grants=defaultdict(Decimal)
    for r in table('data/raw/province/alberta_government_policing_grant_rows.csv'):grants[int(r['source_fiscal_start'])]+=Decimal(r['Amount'].replace(',',''))
    for r in table('data/clean/province_annual.csv'):
        y=int(r['year']); assert prov[y]==int(r['consolidated_police_services_cad'])
        if r['provincial_municipal_policing_grants_cad']:assert grants[y]==Decimal(r['provincial_municipal_policing_grants_cad'])
    print('All checked source, chart, episode, regression and provincial cells reconciled.')
if __name__=='__main__':main()
