"""Retrieve source cells for Calgary's operating expenditures. Use a temporary cache.

Requires lxml and pdftotext. Rebuild a new download in an empty directory, then
review any changed totals or source hashes before updating the archived extract.
"""
import argparse, csv, hashlib, json, re, subprocess, urllib.request
from pathlib import Path
from lxml import html

ROOT=Path(__file__).resolve().parents[1]
SOURCES=[
 ('review','https://edmontonpolicecommission.com/wp-content/uploads/2024/08/Police-Budgeting-Final-Report_June-2022-002.pdf','Community Safety Knowledge Alliance; commissioned by Edmonton Police Commission and Peel Regional Police Board','Appendix D, printed p. 71 (PDF page 75), Actual Gross Expenditures, Calgary row','pdf',75),
 ('2021','https://www.calgary.ca/content/dam/www/cfod/finance/documents/plans-budgets-and-financial-reports/2023-2026-service-plans-budgets/2023-2026-service-plans-budgets-supplemental-information.pdf','City of Calgary','C2022-1051, revised attachment 8, Figure 3, printed p. 14 (PDF page 15), Police Services Expenditures, 2021 actuals','pdf',15),
 ('2023','https://www.calgary.ca/content/dam/www/cps/documents/business-plans-and-budgets/service-action-plans/2023%20Annual%20Report.pdf','Calgary Police Commission and Calgary Police Service','2023 report, printed and PDF page 38, Operating budget, Total Expenditures, 2023 (Actual)','pdf',38),
 ('2024','https://www.calgarypolice.ca/transparency-and-accountability/annual-reports/2024-annual-report.html','Calgary Police Commission and Calgary Police Service','Operating Budget, Total Expenditures row, 2024 (Actual)','html',None),
 ('2025','https://www.calgarypolice.ca/transparency-and-accountability/annual-reports/2025-annual-report.html','Calgary Police Commission and Calgary Police Service','Operating Budget, Total Expenditures row, 2025 (Actual)','html',None)]
NET22='https://www.calgary.ca/content/dam/www/cfod/finance/documents/plans-budgets-and-financial-reports/plans-and-budget-2019-2022/2022-Performance-Report-Service-Pages.pdf#page=207'
FIELDS=['city','year','source_id','measure','observed_cell','multiplier','source_url','locator']
def get(cache,out,metadata):
 cache.mkdir(parents=True,exist_ok=True);out.parent.mkdir(parents=True,exist_ok=True);metadata.parent.mkdir(parents=True,exist_ok=True)
 rows=[]; manifest=[]
 for k,url,publisher,locator,fmt,pg in SOURCES:
  f=cache/k
  if not f.exists():
   request=urllib.request.Request(url,headers={'User-Agent':'Edmonton police expenditure replication'})
   with urllib.request.urlopen(request,timeout=90) as r: f.write_bytes(r.read())
  data=f.read_bytes()
  vals=[]
  if fmt=='pdf':
   assert data[:5]==b'%PDF-'
   s=subprocess.check_output(['pdftotext','-f',str(pg),'-l',str(pg),'-layout',str(f),'-'],encoding='utf8')
   if k=='review':
    assert 'Actual Gross Expenditures' in s and 'Average' in s and '2010' in s and '2020' in s
    r=re.search(r'(?m)^Calgary\s+(.*)$',s)[1]
    v=re.findall(r'\$[\d,]+',r)
    assert len(v)==12 and abs(round(sum(int(a[1:].replace(',','')) for a in v[:-1])/11)-int(v[-1][1:].replace(',','')))<=1
    vals=[(y,x,1) for y,x in zip(range(2010,2021),v[:-1])]
   if k=='2021':
    assert 'actuals' in s and '($000s)' in s and '2021' in s
    row=re.search(r'Police Services\s*\n\s*Expenditures\s+([\d,]+)',s)
    vals=[(2021,row[1],1000)]
   if k=='2023':
    assert '(Actual)' in s and 'rounded to $ millions' in s
    row=re.search(r'(?i)Total Expenditures\s+(\d+)\s+(\d+)\s+(\d+)',s)
    vals=[(2023,row[2],1000000)]
  else:
   p=html.fromstring(data)
   target=None
   for t in p.xpath('//table'):
    cells=[[' '.join(c.text_content().split()) for c in rr.xpath('./td|./th')] for rr in t.xpath('.//tr')]
    if cells and cells[0][0]=='Expenditures' and f'{k} (Actual)' in cells[0]:
     idx=cells[0].index(f'{k} (Actual)')
     for rr in cells[1:]:
      if rr[0]=='Total Expenditures':
       assert target is None
       target=rr[idx]
   assert target is not None
   vals=[(int(k),target,1000000)]
  for y,value,mult in vals:
   rows.append(dict(zip(FIELDS,('Calgary',y,k,'gross_actual',value,mult,url+('#page='+str(pg) if pg else ''),locator))))
  manifest.append(dict(id=k,url=url,publisher=publisher,location=locator,reference_years=[v[0] for v in vals],source_bytes=len(data),download_sha256=hashlib.sha256(data).hexdigest(),status='Actual, gross operating expenditures before funding and recoveries',extraction='pdftotext -layout, one-based PDF page, regex' if fmt=='pdf' else 'lxml, operating table, exact header and row labels'))
 rows.append(dict(zip(FIELDS,('Calgary',2022,'net22','missing_gross','',1,NET22,'EC2023-0065, Attachment 3, p. 207. Actual net operating and capital spend separately disclosed. No comparable gross-actual entry verified.'))))
 rows.sort(key=lambda r:r['year'])
 with out.open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n');w.writeheader();w.writerows(rows)
 metadata.write_text(json.dumps(dict(verified_as_of='2026-12-10',sources=manifest,excluded_2022=dict(url=NET22,reason='Net operating expenditure $433.1m; unavailable on gross service basis in reviewed publication. No substitution.')),indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path,required=True);p.add_argument('--extract',type=Path,default=ROOT/'data/raw/peer/source_cells.csv');p.add_argument('--metadata',type=Path,default=ROOT/'data/metadata/peer_sources.json')
 a=p.parse_args();get(a.cache,a.extract,a.metadata)
