"""Two-city descriptive comparisons and an independent check of Edmonton results.

Uses the archived Statistics Canada extract to reconstruct outcomes by service
and verifies all rates with a separate transformation. The start of a window
is a level, not a year of change. Every lag is one calendar year. A gap in
Calgary's service expenditure stays missing and never becomes a multiyear lag.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1];CLEAN=ROOT/'data/clean'
CITY={'Edmonton, Alberta, municipal [48033]':'Edmonton','Calgary, Alberta, municipal [48014]':'Calgary'}
OUTCOMES=['violent_rate','nonviolent_rate','robbery_rate']
WINDOWS=[(2010,2019),(2015,2019),(2010,2025),(2019,2025),(2022,2025),(2023,2025),(2024,2025)]
def panel():
 ucr=pd.read_csv(ROOT/'data/raw/crime/ucr_extract.csv.gz',encoding='utf-8-sig',low_memory=False)
 ucr=ucr[ucr.GEO.isin(CITY)].copy()
 ucr['city']=ucr.GEO.map(CITY);ucr['code']=ucr.Violations.str.extract(r'\[(\d+)\]$')[0].astype(int)
 ucr=ucr[ucr.code.isin([50,100,160,200,300])]
 assert not ucr.duplicated(['city','REF_DATE','code','Statistics']).any() and pd.to_numeric(ucr.VALUE).notna().all()
 observed=ucr.pivot(index=['city','REF_DATE'],columns=['Statistics','code'],values='VALUE')
 observed.index=observed.index.set_names(['city','year']);cnt=observed['Actual incidents'];rate=observed['Rate per 100,000 population']
 assert ((cnt[200]+cnt[300]+cnt[100])==cnt[50]).all()
 official=pd.read_csv(CLEAN/'crime_service_year.csv').query('city in ["Edmonton","Calgary"]').set_index(['city','year']).sort_index()
 assert observed.index.equals(official.index)
 assert np.array_equal(official.violent_count,cnt[100]) and np.array_equal(official.robbery_count,cnt[160]) and np.array_equal(official.nonviolent_count,cnt[200]+cnt[300])
 built=pd.DataFrame({'population':official.population,'violent_rate':rate[100],
     'nonviolent_rate':np.round((cnt[200]+cnt[300])*100000/official.population,2),'robbery_rate':rate[160]})
 # Independent nonviolent cross-check with published component rates bounds.
 assert np.abs(built.nonviolent_rate-(rate[200]+rate[300])).max()<.015
 assert np.abs(built.nonviolent_rate-(rate[50]-rate[100])).max()<.015
 assert np.allclose(built[OUTCOMES],official[OUTCOMES],rtol=0,atol=.001)
 cpi=pd.read_csv(CLEAN/'context_cpi.csv').rename(columns={'geography':'city'}).set_index(['city','year']).cpi_2002_100
 b=built.join(cpi)
 for c,src in [('Edmonton','spending_annual.csv'),('Calgary','peer_spending.csv')]:
  s=pd.read_csv(CLEAN/src).set_index('year').gross_actual_cad.reindex(b.loc[c].index)
  b.loc[(c,s.index),'gross_actual_cad']=s.values
 b['real_per_resident']=b.gross_actual_cad*b.cpi_2002_100.groupby('city').transform(lambda v:v.loc[(v.index.get_level_values('city')[0],2025)])/b.cpi_2002_100/b.population
 return b
def export(df,name):
 df.to_csv(CLEAN/(name+'.csv'),index=False,float_format='%.8g',lineterminator='\n')
def assemble():
 b=panel()
 per=[];diag=[];ev=[]
 for city in CITY.values():
  z=b.loc[city].sort_index()
  assert z.index.is_unique and np.array_equal(z.index,np.arange(z.index[0],z.index[-1]+1))
  for a,e in WINDOWS:
   for measure in OUTCOMES+['gross_actual_cad','real_per_resident']:
    start,end=z.loc[[a,e],measure]
    per.append(dict(city=city,start=a,end=e,measure=measure,start_level=start,end_level=end,
     pct_change=100*(end/start-1) if pd.notna(start) and pd.notna(end) else None,
     absolute_change=end-start,cagr_pct=100*((end/start)**(1/(e-a))-1) if pd.notna(start) and pd.notna(end) else None))
  for a in ([2007,2009,2010] if city=='Edmonton' else [2010]):
   zsub=z.loc[a:2025].copy(); delta=np.log(zsub[['real_per_resident']+OUTCOMES]).diff()
   for y in OUTCOMES:
    t=pd.DataFrame({'d_spend':delta.real_per_resident,'current':delta[y],'future':delta[y].shift(-1),'next_year':delta.index+1})
    # Positive values rise. Negative difference between successive log growth rates = growing more slowly or falling faster.
    t['acceleration']=t.future-t.current
    valid=t[t.d_spend.notna()&t.future.notna()&t.current.notna()].copy()
    group=t.dropna(subset=['d_spend','current'])
    u=valid.loc[valid.d_spend.gt(0)];f=valid.loc[valid.d_spend.le(0)]
    diag.append(dict(city=city,start=a,end=2025,outcome=y,contemporaneous_pairs=len(group),
     same_year_log_change_r=t.d_spend.corr(t.current),following_year_pairs=len(valid),
     following_year_log_change_r=valid.d_spend.corr(valid.future),increases_with_followup=len(u),
     falls_after_increase=int((u.future<0).sum()),slower_after_increase=int((u.acceleration<0).sum()),
     nonincreases_with_followup=len(f),falls_after_nonincrease=int((f.future<0).sum()),slower_after_nonincrease=int((f.acceleration<0).sum())))
    if a!=2010: continue
    for index,row in valid.iterrows():
     ev.append(dict(city=city,increase_year=index,following_year=int(row.next_year),outcome=y,
                    pct_spend_growth=100*np.expm1(row.d_spend),pct_rate_growth_current=100*np.expm1(row.current),
                    pct_rate_growth_next=100*np.expm1(row.future),rise_in_real_per_resident_spend=int(row.d_spend>0),
                    lower_rate_next_year=int(row.future<0),slower_rate_growth_next_year=int(row.acceleration<0)))
 export(pd.DataFrame(per),'peer_period_changes'); export(pd.DataFrame(diag),'peer_growth_checks');export(pd.DataFrame(ev),'peer_annual_transitions')
 return b
if __name__=='__main__':assemble()
