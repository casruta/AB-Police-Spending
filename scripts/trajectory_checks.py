"""Additional timing check: violence was already rising BEFORE spending increased."""
from pathlib import Path
import numpy as np
import pandas as pd
from analyse import CLEAN, OUT, OUTCOMES, prep, statistics, xy
def main():
    panel=pd.read_csv(CLEAN/'matched_annual_panel.csv')
    prior=[]; probes=[]; omissions=[]
    for name,g in panel.groupby('series'):
        for k in OUTCOMES:
            z=prep(g,k)
            for t in z.index:
                if t-1 not in z.index or t+1 not in z.index:continue
                before,sp,at,after=z.gy[t-1],z.gx[t],z.gy[t],z.gy[t+1]
                if not np.isfinite([before,sp,at,after]).all() or before<=0:continue
                prior.append(dict(series=name,outcome=k,spending_year=t,prior_crime_growth_pct=before,spending_growth_pct=sp,
                    current_crime_growth_pct=at,next_crime_growth_pct=after,spending_rose=sp>0,
                    slower_in_spend_year=at<before,slower_in_following_year_vs_prior=after<before))
            for timing in ['same year','next year']:
                x,y=xy(z,timing)
                tests={'omit spending change in 2019':(x.mask(x.index==2019),y),'omit spending change in 2022':(x.mask(x.index==2022),y)}
                if name=='Alberta municipal grant' or ('government' in name.lower() and name!='Alberta provincial and local'):
                    # Full sensitivity uses fiscal END label for nominal money, and end-calendar CPI/population.
                    adj=g.sort_values('year').copy()
                    adj['real_pc']=(adj.gross_actual_cad.shift(1)*g.loc[g.year==2025,'cpi'].iloc[0]/adj.cpi/adj.population)
                    tests['assign fiscal expenditure to ending year']=xy(prep(adj,k),timing)
                if name=='Alberta government contract program':
                    # Alberta Justice and Solicitor General 2021/22, PDF p139, distinct contingency vote.
                    adj=g.sort_values('year').copy()
                    named=pd.read_csv(CLEAN/'province_contract_contingency.csv').set_index('year').named_contingency_actual_cad
                    assert list(named.index)==[2021]
                    amount=adj.gross_actual_cad+adj.year.map(named).fillna(0)
                    adj['real_pc']=amount*adj.loc[adj.year==2025,'cpi'].iloc[0]/adj.cpi/adj.population
                    tests['add verified 2021-22 program contingency only']=xy(prep(adj,k),timing)
                for key,(xx,yy) in tests.items():
                    q=statistics(xx,yy)
                    probes.append(dict(series=name,outcome=k,variant=key,timing=timing,n=q['n'],pearson_r=q.get('pearson_r',np.nan)))
            for yr in sorted(g.year.unique()):
                alt=g.copy(); alt.loc[alt.year.eq(yr),['real_pc',k+'_rate']]=np.nan
                for timing in ['same year','next year']:
                    xx,yy=xy(prep(alt,k),timing)
                    usable=pd.concat([xx,yy],axis=1).dropna()
                    omissions.append(dict(series=name,outcome=k,omitted_raw_year=yr,timing=timing,n=len(usable),pearson_r=usable.iloc[:,0].corr(usable.iloc[:,1])))
            lead=statistics(z.dy,z.dx.shift(-1))
            probes.append(dict(series=name,outcome=k,variant='reversed ordering',timing='crime growth vs following spending growth',n=lead['n'],pearson_r=lead.get('pearson_r',np.nan)))
    pd.DataFrame(prior).to_csv(OUT/'prior_rising_crime.csv',index=False,float_format='%.8g')
    pd.DataFrame(omissions).to_csv(OUT/'omitted_years.csv',index=False,float_format='%.8g')
    pd.DataFrame(probes).to_csv(OUT/'additional_checks.csv',index=False,float_format='%.8g')
if __name__=='__main__':main()
