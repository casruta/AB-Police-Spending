"""Build Calgary police-service actual gross expenditure from reviewed source cells."""
import csv
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def main():
 data=ROOT/'data/raw/peer/source_cells.csv'
 with data.open(encoding='utf8') as f: rows=list(csv.DictReader(f))
 assert len(rows)==len({r['year'] for r in rows})==16
 assert [int(r['year']) for r in rows]==list(range(2010,2026))
 out=[]
 for r in rows:
  value=r['observed_cell'].replace('$','').replace(',','')
  assert r['city']=='Calgary' and r['source_url'].startswith('https://') and len(r['locator'])>20
  if r['measure']=='missing_gross':
   assert r['year']=='2022' and r['source_id']=='net22' and value==''
   amt=None
  else:
   assert r['measure']=='gross_actual'
   amt=int(Decimal(value)*Decimal(r['multiplier']))
   assert 300_000_000<amt<750_000_000
  out.append({'year':r['year'],'gross_actual_cad':amt,'gross_source_id':r['source_id'],'source_reporting_increment_cad':r['multiplier'] if amt else None,'availability':'actual' if amt else 'unavailable on like service gross basis'})
 selected={int(r['year']):r['gross_actual_cad'] for r in out}
 assert all(selected[x]==y for x,y in {2010:362320045,2019:499177436,2020:494683082,2021:515168000,2022:None,2023:592000000,2024:611000000,2025:671000000}.items())
 with (ROOT/'data/clean/peer_spending.csv').open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
if __name__=='__main__':main()
