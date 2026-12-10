#!/usr/bin/env python3
"""Update Alberta FIR cells from official workbooks. Network optional with --cache DIR."""
from pathlib import Path
import argparse, csv, hashlib, io, json, re, zipfile
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
CATALOG="https://open.alberta.ca/api/3/action/package_show?id=cde4c4fd-a0b2-4816-af43-13de7a3fd3e3"
ID='cde4c4fd-a0b2-4816-af43-13de7a3fd3e3'
def save(path,columns,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        cw=csv.DictWriter(f,columns,lineterminator='\n');cw.writeheader();cw.writerows(rows)
def get(u):
    with urlopen(Request(u,headers={'User-Agent':'Mozilla/5.0 (Edmonton research)'}),timeout=120) as f: return f.read()
def extract(cache=None):
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter
    # URLs pinned to accepted official editions. Check the catalogue before substituting revised inputs.
    met=ROOT/'data/metadata/spending'
    resources=json.loads((met/'fir_resources.json').read_text())
    rows=[];snapshots=[]
    for name,url in sorted(resources.items()):
        b=(cache/name).read_bytes() if cache else get(url)
        snapshots.append(dict(name=name,url=url,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
        if name.endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                workbooks={n:z.read(n) for n in z.namelist() if n.endswith('.xlsx')}
        else: workbooks={name:b}
        for workbook,wb in workbooks.items():
            y=int(re.search(r'20\d\d',workbook)[0])
            w=load_workbook(io.BytesIO(wb),read_only=True,data_only=True)
            for sheet,schema in [('C(1)-Revenue',['police_revenue','police_expense']),('E(3)-Amortization',['police_amortization'])]:
                s=w[sheet]; it=iter(s.values);title=next(it)[3];header=next(it)
                inds=[i for i,v in enumerate(header) if v=='Police']
                assert len(inds)==len(schema),(sheet,y)
                if len(inds)==2: assert inds[0] < header.index('Total Revenue') < inds[1],(y,header)
                for row_number,row in enumerate(it,3):
                    if row[3] not in ('EDMONTON','CALGARY') or row[1]!='City': continue
                    assert int(row[0])==y and ('0'+str(row[2]))[-4:]=={'EDMONTON':'0098','CALGARY':'0046'}[row[3]],row[:4]
                    for i,measure in zip(inds,schema):
                        assert isinstance(row[i],(float,int))
                        rows.append(dict(source=name,workbook=workbook,year=y,municipality=row[3],schedule=sheet,cell=f'{get_column_letter(i+1)}{row_number}',original_header=header[i],measure=measure,original_value=row[i],unit='CAD'))
            w.close()
    assert len(rows)==17*2*3
    save(ROOT/'data/raw/spending/fir_cells.csv',list(rows[0]),sorted(rows,key=lambda r:(r['year'],r['municipality'],r['measure'])))
    save(met/'fir_manifest.csv',list(snapshots[0]),snapshots)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path);args=p.parse_args();extract(args.cache)
