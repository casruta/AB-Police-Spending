"""Matched annual exposures and outcomes. All transformations and diagnostics are descriptive."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
import statsmodels.api as sm

ROOT=Path(__file__).resolve().parents[1]
CLEAN=ROOT/'data'/'clean'
OUT=ROOT/'output'/'tables'
OUTCOMES=('violent','nonviolent','robbery')
BASE='Edmonton EPS'
MODES=('levels','same year','next year','two years later','next growth change')
def load_inputs():
    c=pd.read_csv(CLEAN/'crime_service_year.csv')
    cpi=pd.read_csv(CLEAN/'context_cpi.csv').rename(columns={'geography':'city','cpi_2002_100':'cpi'})
    ac=cpi.query("city=='Alberta'").set_index('year').cpi
    ms=(c.merge(cpi[['city','year','cpi']],on=['city','year'],validate='1:1')
          .assign(ab_cpi=lambda x:x.year.map(ac)))
    # One row per geography / exposure / calendar label. Different accounting series never spliced.
    inputs=pd.read_csv(ROOT/'data'/'metadata'/'analysis_exposures.csv')
    frames=[]
    for rec in inputs.itertuples():
        if str(rec.include)!='1': continue
        a=pd.read_csv(CLEAN/rec.file)
        if pd.notna(rec.filter_col): a=a[a[rec.filter_col].astype(str)==str(rec.filter_value)]
        a=a.rename(columns={rec.year_col:'year',rec.amount_col:'gross_actual_cad'})
        if rec.year_col!='year' and a.columns.tolist().count('year')>1: raise ValueError('two year columns')
        a=a[['year','gross_actual_cad']].dropna().assign(gross_actual_cad=lambda x: x.gross_actual_cad*rec.factor)
        assert not a.year.duplicated().any()
        subset=ms[(ms.city==rec.city)&(ms.year>=max(rec.start_year,2010))&(ms.year<=2025)]
        a=subset.merge(a,on='year',how='left',validate='1:1').assign(series=rec.series)
        c25=float(cpi.loc[(cpi.city==rec.city)&(cpi.year==2025),'cpi'].iloc[0])
        a['real_total']=a.gross_actual_cad*c25/a.cpi
        a['real_pc']=a.real_total/a.population
        a['pc_using_ab_cpi']=a.gross_actual_cad*ac.loc[2025]/a.ab_cpi/a.population
        a['nominal_pc']=a.gross_actual_cad/a.population
        a['real_pc_low']=a.real_total/a.population_high
        a['real_pc_high']=a.real_total/a.population_low
        a['period_basis']='calendar year'
        a['finance_status']=np.where(a.gross_actual_cad.notna(),'actual','unavailable')
        if rec.series in ['Alberta government contract program','Alberta municipal grant']:
            a['period_basis']='April-March fiscal year, labelled by start year'
        if rec.series=='Alberta provincial and local':
            a['period_basis']='fiscal year-end nearest December 31'
            a['finance_status']=a.year.map(pd.read_csv(CLEAN/rec.file).set_index('year').consolidated_status).fillna('published')
        a['nominal_spending_cad']=a.gross_actual_cad
        frames.append(a)
    p=pd.concat(frames,ignore_index=True).sort_values(['series','year'])
    assert not p.duplicated(['series','year']).any()
    first=['series','city','year','period_basis','finance_status','nominal_spending_cad','real_total','real_pc','population','violent_count','violent_rate','nonviolent_count','nonviolent_rate','robbery_count','robbery_rate']
    return p[first+[c for c in p.columns if c not in first]]

def prep(g, outcome, spend='real_pc'):
    """Full yearly index before diff/lag; a missing year cannot create a multi-year jump."""
    g=g.set_index('year').sort_index()
    g=g.reindex(range(int(g.index.min()),int(g.index.max())+1))
    y=g[outcome+'_rate']; x=g[spend]
    z=pd.DataFrame({'x':x,'y':y, 'dx':np.log(x).diff(), 'dy':np.log(y).diff(),
                    'gx':100*x.pct_change(fill_method=None),'gy':100*y.pct_change(fill_method=None)})
    z['acc_next']=z.gy.shift(-1)-z.gy
    return z
def xy(z,mode):
    if mode=='levels':return z.x,z.y
    if mode=='same year':return z.dx,z.dy
    if mode=='next year':return z.dx,z.dy.shift(-1)
    if mode=='two years later':return z.dx,z.dy.shift(-2)
    if mode=='next growth change':return z.dx,z.acc_next
    raise KeyError(mode)
def statistics(x,y):
    xy0=pd.concat([x.rename('x'),y.rename('y')],axis=1).dropna()
    n=len(xy0); result={'n':n}
    if n<4 or xy0.x.nunique()<2 or xy0.y.nunique()<2: return result
    x=xy0.x.to_numpy(); y=xy0.y.to_numpy()
    r=pearsonr(x,y).statistic; rho=spearmanr(x,y).statistic
    fit=sm.OLS(y,sm.add_constant(x)).fit()
    hc=fit.get_robustcov_results(cov_type='HC3',use_t=True)
    hac=fit.get_robustcov_results(cov_type='HAC',maxlags=1,use_correction=True,use_t=True)
    # Removing a pair from centered cross-products gives every leave-one-pair
    # correlation in one pass. Avoid thousands of redundant significance tests.
    u,v=x-x.mean(),y-y.mean(); w=n/(n-1)
    denom=np.sqrt(np.maximum(0.,(u@u-w*u*u)*(v@v-w*v*v)))
    leave=np.divide(u@v-w*u*v,denom,out=np.full(n,np.nan),where=denom>0)
    return dict(n=n,pearson_r=r,spearman_rho=rho,slope=fit.params[1],hc3_lo=hc.conf_int()[1,0],
        hc3_hi=hc.conf_int()[1,1],hac1_lo=hac.conf_int()[1,0],hac1_hi=hac.conf_int()[1,1],
        loo_r_min=np.nanmin(leave),loo_r_max=np.nanmax(leave),x_min=x.min(),x_max=x.max(),input_years=','.join(map(str,xy0.index)))
def calc(p):
    results=[]; episodes=[]; edges=[]; sensitivity=[]
    for series,g in p.groupby('series',sort=False):
        c=g.set_index('year')
        for lo,hi in ((2010,2019),(2010,2025),(2019,2025),(2020,2021),(2022,2025),(2023,2025),(2024,2025)):
            if lo not in c.index or hi not in c.index:continue
            for m in ('gross_actual_cad','real_total','real_pc','population','violent_count','violent_rate','nonviolent_count','nonviolent_rate','robbery_count','robbery_rate','property_rate','other_rate','csi','violent_csi','nonviolent_csi'):
                x,y=c.loc[lo,m],c.loc[hi,m]
                if np.isfinite(x) and np.isfinite(y):edges.append([series,lo,hi,m,x,y,y-x,100*(y/x-1)])
        for k in OUTCOMES:
            z=prep(g,k)
            for m in MODES:
                x,y=xy(z,m); s=statistics(x,y)
                results.append(dict(series=series,outcome=k,timing=m,**s))
            for t in z.index:
                if t+1 not in z.index:continue
                sx,gy,gn=z.loc[t,'gx'],z.loc[t,'gy'],z.loc[t+1,'gy']
                if not np.isfinite([sx,gy,gn]).all():continue
                status=('outright fall' if gn<0 else 'flat next year' if abs(gn)<1e-10 else
                        'slower rise' if gn<gy-1e-10 else 'same growth' if abs(gn-gy)<1e-10 else 'faster growth')
                episodes.append([series,k,t,t+1,sx,gy,gn,gn-gy,
                    'both rose' if sx>0 and gy>0 else 'crime rose, spending did not' if gy>0 else 'crime did not rise',status,gn<gy])
            if k in OUTCOMES:
                # Exclude entire raw years before differencing, including their contribution to lagged pairs.
                for name in ('omit pandemic','province CPI','nominal per resident','real total','lower population bound','upper population bound','before 2020','exclude latest'):
                    zz=g.copy(); am='real_pc'
                    if name=='omit pandemic': zz.loc[zz.year.isin([2020,2021]),['real_pc',k+'_rate']]=np.nan
                    if name=='exclude latest':zz=zz[zz.year<2025]
                    if name=='before 2020':zz=zz[zz.year<2020]
                    am={'province CPI':'pc_using_ab_cpi','nominal per resident':'nominal_pc','real total':'real_total','lower population bound':'real_pc_high','upper population bound':'real_pc_low'}.get(name,am)
                    z2=prep(zz,k,am)
                    for timing in ('same year','next year'):
                        q=statistics(*xy(z2,timing))
                        sensitivity.append(dict(series=series,outcome=k,variant=name,timing=timing,**q))
    a=pd.DataFrame(results); s=pd.DataFrame(sensitivity)
    for df in [a,s]:
        for col in ('slope','hc3_lo','hc3_hi','hac1_lo','hac1_hi'):
            df[col+'_per1pct']=np.where(df.timing.isin(['same year','next year','two years later']),100*np.expm1(np.log1p(.01)*df[col]),np.nan)
    e=pd.DataFrame(episodes,columns='series outcome year next_year spending_growth_pct crime_growth_pct next_crime_growth_pct growth_change_pp group next_outcome slower'.split())
    d=pd.DataFrame(edges,columns='series from_year to_year metric start end absolute_change percent_change'.split())
    return a,d,e,s
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    p=load_inputs(); a,d,e,s=calc(p)
    p.to_csv(CLEAN/'matched_annual_panel.csv',index=False,float_format='%.10g')
    for f,df in [('associations',a),('period_changes',d),('growth_episodes',e),('sensitivity',s)]:
        df.to_csv(OUT/(f+'.csv'),index=False,float_format='%.10g')
    return p,a,d,e,s
if __name__=='__main__': main()
