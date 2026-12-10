"""Independent reconciliation of the two-city headline outputs after both analyses run."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1];C=ROOT/'data/clean';T=ROOT/'output/tables'
def run():
 di=pd.read_csv(C/'peer_growth_checks.csv'); pp=pd.read_csv(C/'peer_period_changes.csv')
 s=pd.read_csv(T/'associations.csv'); main=pd.read_csv(T/'period_changes.csv')
 episodes=pd.read_csv(T/'growth_episodes.csv'); transitions=pd.read_csv(C/'peer_annual_transitions.csv')
 assert len(di[di.start.eq(2010)])==6
 counts=dict(correlations=0,period_metrics=0,transitions=0)
 for city,name in [('Edmonton','Edmonton EPS'),('Calgary','Calgary CPS')]:
  for rec in di.query('city==@city and start==2010').itertuples():
   o=rec.outcome.replace('_rate','')
   for t,ind,n in [('same year',rec.same_year_log_change_r,rec.contemporaneous_pairs),('next year',rec.following_year_log_change_r,rec.following_year_pairs)]:
    hit=s.loc[s.series.eq(name) & s.outcome.eq(o) & s.timing.eq(t)]
    assert len(hit)==1 and hit.n.iloc[0]==n and np.isclose(hit.pearson_r.iloc[0],ind,atol=1e-7)
    counts['correlations']+=1
  for rec in pp.query('city==@city').itertuples():
   m={'real_per_resident':'real_pc'}.get(rec.measure,rec.measure)
   h=main[main.series.eq(name)& main.from_year.eq(rec.start)&main.to_year.eq(rec.end)&main.metric.eq(m)]
   if (rec.start,rec.end)==(2015,2019) or pd.isna(rec.pct_change):continue
   assert len(h)==1 and np.isclose(h.percent_change.iloc[0],rec.pct_change,atol=1e-6)
   counts['period_metrics']+=1
  for rec in transitions.query('city==@city').itertuples():
   k=rec.outcome.replace('_rate','')
   h=episodes[episodes.series.eq(name)&episodes.year.eq(rec.increase_year)&episodes.outcome.eq(k)]
   assert len(h)==1 and h.next_year.iloc[0]==rec.following_year and h.slower.iloc[0]==bool(rec.slower_rate_growth_next_year)
   assert np.allclose([h.crime_growth_pct.iloc[0],h.next_crime_growth_pct.iloc[0],h.spending_growth_pct.iloc[0]],
                      [rec.pct_rate_growth_current,rec.pct_rate_growth_next,rec.pct_spend_growth],atol=1e-5)
   counts['transitions']+=1
 print('Two-city independent cross-checks passed:',counts)
if __name__=='__main__':run()
