"""Validate source extracts and generate municipal/provincial crime panels offline."""
import csv
import gzip
import hashlib
import json
import re
from collections import defaultdict, Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, META = ROOT/'data/raw/crime', ROOT/'data/clean', ROOT/'data/metadata/crime'
AREAS = {'Alberta [48]':'Alberta','Calgary, Alberta, municipal [48014]':'Calgary','Edmonton, Alberta, municipal [48033]':'Edmonton'}
GROUPS = {50:'total',100:'violent',160:'robbery',200:'property',300:'other'}
CSI = {'Crime severity index':'csi','Violent crime severity index':'violent_csi','Non-violent crime severity index':'nonviolent_csi'}
DETAIL = {160:'Total robbery',110:'Homicide',1430:'Assault, level 1',1420:'Assault, level 2, weapon or bodily harm',1410:'Assault, level 3, aggravated',1330:'Sexual assault, level 1',1320:'Sexual assault, level 2, weapon or bodily harm',1310:'Sexual assault, level 3, aggravated',1627:'Uttering threats',210:'Total breaking and entering',220:'Total theft of motor vehicle',250:'Total mischief',2143:'Shoplifting $5,000 or under',2142:'Theft $5,000 or under from a motor vehicle',330:'Total administration of justice violations',3456:'Child Sexual Abuse and Exploitation Material (Making or Distributing)'}
YEARS = range(1998,2026)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def read_gz(name):
    with gzip.open(RAW/name,'rt',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def save(path, records):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf-8',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(records)
def bounds(cc):
    """Intersect integer populations admissible for every nonzero count and published rounded rate."""
    low,high,n=1,10**9,0
    for key,x in cc.items():
        if not x['count']['VALUE']: continue
        count=int(x['count']['VALUE']); rate=x['rate']['VALUE']
        if not count: continue
        scale = 10**int(x['rate']['DECIMALS'])
        assert scale==100
        cent = int(Decimal(rate)*scale)
        twice_num=2*count*100000*scale
        # Closed endpoints permit either conventional tie rule.
        low=max(low,-(-twice_num//(2*cent+1)))
        if cent: high=min(high,twice_num//(2*cent-1))
        n+=1
    if high<low:raise ValueError(f'Population intervals failed {low} {high}')
    return low,high,n
def main():
    archives = json.loads((META/'source_archives.json').read_text())
    for s in archives:
        assert digest(RAW/s['filename'])==s['extract_sha256']
        assert digest(RAW/s['filename'].replace('extract.csv.gz','table_metadata.csv'))==s['table_metadata_sha256']
    cube = defaultdict(lambda:defaultdict(dict)); severity=defaultdict(dict); keyset={(c,y) for c in AREAS.values() for y in YEARS}
    for row in read_gz('ucr_extract.csv.gz'):
        geo=AREAS[row['GEO']]; year=int(row['REF_DATE']); code=int(re.search(r'\[(\d+)\]$',row['Violations'])[1])
        assert row['SCALAR_FACTOR']=='units' and row['SCALAR_ID']=='0'
        stat={'Rate per 100,000 population':'rate','Actual incidents':'count'}[row['Statistics']]
        assert (stat,row['UOM'],row['DECIMALS']) in {('rate','Rate','2'),('count','Number','0')}
        assert (row['STATUS']=='' and row['VALUE']!='' and Decimal(row['VALUE'])>=0) or (row['STATUS']=='..' and row['VALUE']=='')
        assert row['SYMBOL']==''
        pair=cube[(geo,year)][code]
        assert stat not in pair
        pair[stat]=row
    for row in read_gz('csi_extract.csv.gz'):
        geo=AREAS[row['GEO']]; year=int(row['REF_DATE'])
        stat=CSI[row['Statistics']]
        assert row['STATUS']==row['SYMBOL']==row['TERMINATED']=='' and row['UOM']=='Index' and row['SCALAR_FACTOR']=='units' and row['DECIMALS']=='2'
        assert stat not in severity[(geo,year)]
        severity[(geo,year)][stat]=Decimal(row['VALUE'])
    assert set(cube)==set(severity)==keyset
    # Direct children of the published violent roll-up form disjoint categories.
    with (RAW/'ucr_table_metadata.csv').open(encoding='utf-8-sig') as meta:
        children={int(r[2].strip('[]')):r[1] for r in csv.reader(meta) if len(r)>=8 and r[0]=='2' and r[4]=='4'}
    assert len(children)==23
    wide=[]; detail=[]; audits=[]; composition=[]
    for city,year in sorted(keyset):
        cc=cube[(city,year)]
        for code,pair in cc.items():
            assert set(pair)=={'count','rate'} and pair['count']['STATUS']==pair['rate']['STATUS']
        low,high,n=bounds(cc)
        # Integer midpoint when the published rounded rows leave >1 compatible choice.
        pop=(low+high)//2
        record={'city':city,'year':year,'population':pop,'population_low':low,'population_high':high}
        for code,name in GROUPS.items():
            assert cc[code]['count']['STATUS']==cc[code]['rate']['STATUS']==''
            record[name+'_count']=int(cc[code]['count']['VALUE']);record[name+'_rate']=Decimal(cc[code]['rate']['VALUE'])
        record['nonviolent_count']=record['total_count']-record['violent_count']
        assert record['nonviolent_count']==record['property_count']+record['other_count']
        # Derive rate from counts and recovered denominator to avoid subtracting rounded rates.
        nr=Decimal(record['nonviolent_count']*100000)/pop
        record['nonviolent_rate']=nr.quantize(Decimal('.01'))
        assert abs(nr-(record['total_rate']-record['violent_rate']))<=Decimal('.011')
        assert abs(nr-(record['property_rate']+record['other_rate']))<=Decimal('.011')
        assert 0<=record['robbery_count']<=record['violent_count']
        assert set(severity[(city,year)])==set(CSI.values())
        record.update(severity[(city,year)]);wide.append(record)
        audits.append({'city':city,'year':year,'population':pop,'min_compatible':low,'max_compatible':high,'compatible_integer_populations':1+high-low,'positive_pairs_checked':n,'max_absolute_rate_error':max(abs(Decimal(q['count']['VALUE'] or 0)*100000/pop-Decimal(q['rate']['VALUE'] or 0)) for q in cc.values()).quantize(Decimal('.000001'))})
        for code,measure in DETAIL.items():
            pair=cc.get(code,{})
            count=pair.get('count',{}); rate=pair.get('rate',{})
            valid=count.get('VALUE') not in ('',None)
            flag='' if valid else ('not available' if pair else 'no source row')
            if code==2143 and year<2009: flag='introduced partway through 2008; annual comparisons start 2009'
            if code==160 and year<=2007:flag='1998–2007 counts revised by Statistics Canada'
            if code==3456 and city=='Edmonton' and year in (2023,2024):flag='northern Alberta ICE file referrals increased'
            if code==2143 and year==2022:flag='online reporting may have raised measured counts'
            if code==3456 and not valid and not flag:flag='not available'
            detail.append({'city':city,'year':year,'ucr_code':code,'violation':measure,'count':count.get('VALUE',''),'rate_per_100k':rate.get('VALUE',''),'count_vector':count.get('VECTOR',''),'rate_vector':rate.get('VECTOR',''),'source_status':count.get('STATUS',''),'comparability_note':flag})
        # The 2019–25 break-down is fully observable across all included geographies.
        if year>=2019:
            components=[]
            for code,measure in children.items():
                pair=cc[code]; count=pair['count']; rate=pair['rate']
                assert count['STATUS']==rate['STATUS']=='' and count['VALUE']!='' and rate['VALUE']!=''
                components.append(int(count['VALUE']))
                composition.append({'city':city,'year':year,'ucr_code':code,'violation':measure,'count':count['VALUE'],'rate_per_100k':rate['VALUE'],'count_vector':count['VECTOR'],'rate_vector':rate['VECTOR']})
            assert sum(components)==record['violent_count']
    save(CLEAN/'crime_violent_composition.csv',composition)
    save(CLEAN/'crime_service_year.csv',wide)
    save(CLEAN/'crime_selected_offences.csv',detail)
    save(META/'population_rounding_audit.csv',audits)
    print(f'{len(wide)} complete service/province-years; {len(detail)} offence rows. Compatible population multiplicities {dict(sorted(Counter(r["compatible_integer_populations"] for r in audits).items()))}')
if __name__=='__main__':main()
