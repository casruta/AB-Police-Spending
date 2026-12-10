"""Fetch omitted Statistics Canada originals from the publisher; validate the pinned vintages."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, hashlib, json, os, subprocess, sys
from urllib.request import Request, urlopen
ROOT=Path(__file__).resolve().parents[1]
def ensure_province():
    md=json.loads((ROOT/'data/metadata/province_source_snapshot.json').read_text())
    name='statcan_10100005_20261126.zip'
    f=ROOT/'data/raw/province'/name; target=md['sha256'][name]
    if f.exists():
        assert hashlib.sha256(f.read_bytes()).hexdigest()==target, 'Review the changed provincial source'
        return
    f.parent.mkdir(exist_ok=True,parents=True)
    with urlopen(Request(md['full_table_url'], headers={'User-Agent':'Edmonton-Police-Study/1.0 (research data replication)'}),timeout=120) as response:
        b=response.read()
    if hashlib.sha256(b).hexdigest()!=target:
        raise ValueError('The public CCOFOG release has changed. Locate the exact vintage or use the versioned cleaned data without substituting observations.')
    f.write_bytes(b)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--province-only',action='store_true');ap.add_argument('--cache',type=Path,default=Path(os.getenv('EDM_RAW_CACHE',ROOT/'work'/'source-cache')));a=ap.parse_args()
    ensure_province()
    if not a.province_only and any(not (ROOT/'data/raw/crime'/f).is_file() for f in ['ucr_extract.csv.gz','csi_extract.csv.gz']):
        subprocess.run([sys.executable,str(ROOT/'scripts/fetch_crime.py'),'--cache',str(a.cache)],check=True)
if __name__=='__main__':main()
