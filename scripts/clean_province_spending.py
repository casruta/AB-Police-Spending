#!/usr/bin/env python3
"""Recreate Alberta police finance series from verified source snapshots. Standard library only."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import subprocess
import tempfile
import zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / 'data/raw/province'
META = BASE / 'data/metadata'
OUT = BASE / 'data/clean/province_annual.csv'
TABLE_FILE = 'statcan_10100005_20261126.zip'
WDS_FILE = 'statcan_v116700235_wds.json'
GRANT_FILE = 'alberta_government_policing_grant_rows.csv'
VECTOR = 'v116700235'
TABLE_URL = 'https://www150.statcan.gc.ca/n1/tbl/csv/10100005-eng.zip'
WDS_URL = 'https://www150.statcan.gc.ca/t1/wds/rest/getDataFromVectorsAndLatestNPeriods'
GRANT_COLUMNS = ['Ministry','BUName','Recipient','Program','Amount','Lottery','PaymentDate','FiscalYear','DisplayFiscalYear']
GRANT_SELECTED_COLUMNS = ['source_fiscal_start','source_record'] + GRANT_COLUMNS
PROGRAM = {**{y:'POLICING ASSISTANCE TO MUNI S' for y in range(2014,2021)}, **{y:'POLICING SUPPORT GRANT' for y in range(2021,2026)}}
SELECTED_MINISTRIES = {'JUSTICE AND SOLICITOR GENERAL','PUBLIC SAFETY AND EMERGENCY SERVICES'}

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def normalize(label: str) -> str:
    return label.strip().strip('"').strip().upper()

def retrieve(url: str, file: Path, extra: list[str]|None=None):
    subprocess.run(['curl','--fail','--silent','--show-error','--location','--retry','2','--max-time','180',*(extra or []),url,'-o',str(file)],check=True)

def raw_from_remote(folder: Path, manifests):
    """Retrieve only into a staging folder. A changed upstream file requires explicit new-vintage review."""
    folder.mkdir(parents=True,exist_ok=True)
    retrieve(TABLE_URL, folder/TABLE_FILE)
    retrieve(WDS_URL, folder/WDS_FILE, ['-H','Content-Type: application/json','-d','[{"vectorId":116700235,"latestN":18}]'])
    auth = json.loads((META/'province_source_snapshot.json').read_text())
    for name in [TABLE_FILE,WDS_FILE]:
        if digest((folder/name).read_bytes()) != auth['sha256'][name]:
            raise ValueError(f'Upstream {name} differs. Review as a new vintage, and retain the archived snapshot.')
    with (folder/GRANT_FILE).open('w', newline='',encoding='utf-8') as f:
        output=csv.DictWriter(f,fieldnames=GRANT_SELECTED_COLUMNS); output.writeheader()
        for yf,m in sorted(manifests.items()):
            y=int(yf)
            with tempfile.TemporaryDirectory() as tmp:
                src=Path(tmp)/'source.csv'; retrieve(m['source_url'],src)
                b=src.read_bytes()
                if digest(b)!=m['sha256']:
                    raise ValueError(f'Government grant download {yf} changed since accession.')
                reader=csv.DictReader(io.StringIO(b.decode(m['encoding']),newline=''))
                assert reader.fieldnames==GRANT_COLUMNS
                count=0
                for count,row in enumerate(reader,1):
                    if normalize(row['Program']) == PROGRAM[y]:
                        output.writerow(dict(row,source_fiscal_start=y,source_record=count))
                assert count==m['file_data_records']
    if digest((folder/GRANT_FILE).read_bytes()) != auth['sha256'][GRANT_FILE]:
        raise ValueError('Selected grant records do not match the saved extract.')

def clean(folder: Path, manifests):
    source=json.loads((META/'province_source_snapshot.json').read_text())
    for f,expected in source['sha256'].items():
        if digest((folder/f).read_bytes())!=expected:
            raise ValueError(f'Snapshot integrity failure for {f}')
    years={}
    with zipfile.ZipFile(folder/TABLE_FILE) as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open('10100005.csv'),encoding='utf-8-sig')):
            if r['VECTOR']!=VECTOR: continue
            y=int(r['REF_DATE'])
            assert r['GEO']=='Alberta' and r['COORDINATE']=='10.2.11'
            assert r['Canadian Classification of Functions of Government (CCOFOG)']=='Police services [7031]'
            assert r['Public sector components']=='Consolidated provincial-territorial and local governments'
            assert r['SCALAR_FACTOR']=='millions' and r['UOM']=='Dollars' and r['DECIMALS']=='0' and not r['STATUS']
            assert y not in years and r['SYMBOL'] in {'','r','p'}
            years[y]={'year':y, 'consolidated_police_services_cad':int(r['VALUE'])*1_000_000,
                      'consolidated_status':{'':'','p':'preliminary','r':'revised'}[r['SYMBOL']],
                      'provincial_municipal_policing_grants_cad':''}
    assert sorted(years)==list(range(2008,2026))
    wds=json.loads((folder/WDS_FILE).read_text())[0]
    assert wds['status']=='SUCCESS' and wds['object']['vectorId']==int(VECTOR[1:])
    points=wds['object']['vectorDataPoint']
    assert len(points)==len(years)
    for p in points:
        y=int(p['refPer'][:4]); a=years[y]
        assert Decimal(str(p['value']))*1_000_000==a['consolidated_police_services_cad']
        assert {0:'',1:'preliminary',3:'revised'}[p['symbolCode']]==a['consolidated_status']
    counts=Counter(); amounts=Counter(); seen=set()
    with (folder/GRANT_FILE).open(newline='',encoding='utf-8') as file:
        rd=csv.DictReader(file); assert rd.fieldnames==GRANT_SELECTED_COLUMNS
        for r in rd:
            y=int(r['source_fiscal_start']); key=(y,int(r['source_record']))
            assert key not in seen and int(r['FiscalYear'])==y
            seen.add(key); assert normalize(r['Program'])==PROGRAM[y]
            assert normalize(r['Ministry']) in SELECTED_MINISTRIES
            amounts[y]+=Decimal(r['Amount']); counts[y]+=1
    assert sorted(counts)==list(range(2014,2026))
    for y in sorted(counts):
        assert counts[y]==manifests[str(y)]['records_selected']
        assert amounts[y]==Decimal(manifests[str(y)]['nominal_cash_cad'])
        years[y]['provincial_municipal_policing_grants_cad']=str(amounts[y])
    assert years[2008]['consolidated_police_services_cad']==820_000_000
    assert years[2025]['consolidated_police_services_cad']==1_885_000_000
    assert amounts[2020]==amounts[2021]==89_760_600
    assert amounts[2025]==Decimal('93006525.47')
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(years[2025])); w.writeheader()
        w.writerows(years[y] for y in sorted(years))
    print(f'{len(years)} years of consolidated expense, {len(amounts)} grant fiscal years, {sum(counts.values())} grant records verified.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-online',action='store_true',help='Download source artifacts to temporary storage and re-extract all annual grants. No existing snapshot is overwritten.')
    args=parser.parse_args(); manifests=json.loads((META/'province_grant_sources.json').read_text())
    if args.verify_online:
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp); raw_from_remote(path,manifests); clean(path,manifests)
    else:
        clean(RAW,manifests)
