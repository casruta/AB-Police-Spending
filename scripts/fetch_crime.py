"""Recreate immutable geographic extracts of Statistics Canada's official full tables.

Use --cache with original zip archives to skip network. For a new vintage, use
a different output directory and review changes (we pin the raw archives).
Requires only Python's standard library; the large CSV is streamed, never unpacked.
"""
import argparse
import gzip
import hashlib
import json
import re
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = {'35100183': 'ucr', '35100190': 'csi'}
GEOS = [b'Alberta [48]', b'Calgary, Alberta, municipal [48014]', b'Edmonton, Alberta, municipal [48033]']
GEO_PATTERN = re.compile(rb'^"\d{4}",(?:"' + rb'"|"'.join(re.escape(g) for g in GEOS) + rb'"),')
STAT_PATTERN = re.compile(rb',"(?:Actual incidents|Rate per 100,000 population)",')
CSI_PATTERN = re.compile(rb',"(?:Crime severity index|Violent crime severity index|Non-violent crime severity index)",')
def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()

def extract(table_id, archive, out):
    prefix = IDS[table_id]
    raw_file = out / (prefix + '_extract.csv.gz')
    meta_file = out / (prefix + '_table_metadata.csv')
    pattern = STAT_PATTERN if prefix == 'ucr' else CSI_PATTERN
    # Reject an archive from another vintage when invoked on the released bundle.
    pinned = ROOT/'data/metadata/crime/source_archives.json'
    h = sha256(archive)
    if pinned.exists():
        record = json.loads(pinned.read_text())
        expected = {x['id']:x['archive_sha256'] for x in record}
        if table_id in expected and h != expected[table_id]:
            raise ValueError(f'Archive {table_id} has been revised. Reconcile it as a new vintage before use.')
    with zipfile.ZipFile(archive) as z:
        meta_file.write_bytes(z.read(table_id + '_MetaData.csv'))
        count=0
        with z.open(table_id + '.csv') as sf, raw_file.open('wb') as target, gzip.GzipFile(filename='', mode='wb', fileobj=target, mtime=0) as small:
            small.write(sf.readline())
            for line in sf:
                if GEO_PATTERN.match(line) and pattern.search(line):
                    small.write(line)
                    count += 1
    if not count: raise RuntimeError('Source format changed or no rows matched.')
    return dict(id=table_id, release='2026-07-22', retrieved='2026-12-10', table_url=f'https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid={table_id}01', archive_url=f'https://www150.statcan.gc.ca/n1/tbl/csv/{table_id}-eng.zip', archive_bytes=archive.stat().st_size,archive_sha256=h, filename=raw_file.name, extract_rows=count, extract_sha256=sha256(raw_file), table_metadata_sha256=sha256(meta_file))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,required=True,help='directory for 35100183-eng.zip (302 MB) and 35100190-eng.zip (1.3 MB)')
    p.add_argument('--output',type=Path,default=ROOT/'data/raw/crime')
    p.add_argument('--manifest', type=Path,default=ROOT/'data/metadata/crime/source_archives.json')
    a=p.parse_args(); a.cache.mkdir(exist_ok=True,parents=True);a.output.mkdir(exist_ok=True,parents=True)
    records=[]
    for i in IDS:
        f=a.cache/(i+'-eng.zip')
        if not f.exists():
            tmp=f.with_suffix('.partial')
            req=urllib.request.Request(f'https://www150.statcan.gc.ca/n1/tbl/csv/{i}-eng.zip',headers={'User-Agent':'Edmonton-Police-Study/1.0 (research data replication)'})
            with urllib.request.urlopen(req,timeout=180) as response, tmp.open('wb') as target:
                for block in iter(lambda:response.read(1048576),b''): target.write(block)
            tmp.rename(f)
        records.append(extract(i,f,a.output))
    a.manifest.parent.mkdir(exist_ok=True,parents=True)
    a.manifest.write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()
