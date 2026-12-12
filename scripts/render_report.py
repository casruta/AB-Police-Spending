"""Render the root README to a searchable and linked print PDF.

Requires Python 3 with lxml, Playwright and PyMuPDF, Pandoc and modern Chromium/Chrome
(131+ for CSS page numbers). Fontconfig embeds specified fonts when available. Use
CHROMIUM_BIN, --chrome, or a browser installed on PATH. Files given with a
relative path are interpreted from the repository root.

    python scripts/render_report.py --private-review --index index.html
    python scripts/render_report.py --branch main --index index.html
"""
from __future__ import annotations
import argparse,base64,html as h,os,re,shutil,subprocess
from pathlib import Path
from urllib.parse import quote,urlsplit,urlunsplit
from lxml import etree,html

ROOT=Path(__file__).resolve().parents[1]
REPO='https://github.com/casruta/AB-Police-Spending'
REF='main'
DEFAULT_BREAKS=()
def repopath(p):
 p=Path(p).expanduser();return p.resolve() if p.is_absolute() else (ROOT/p).resolve()
def browser(explicit,playwright_path):
 for s in (explicit,os.getenv('CHROMIUM_BIN'),shutil.which('google-chrome'),shutil.which('chromium'),
           shutil.which('chromium-browser'),shutil.which('chrome'),playwright_path):
  if not s:continue
  try:
   if os.name == 'nt' and Path(s).is_file() and Path(s).name in {'chrome.exe','chrome-headless-shell.exe'}:
    return s
   v=subprocess.run([s,'--version'],capture_output=True,text=True,timeout=9)
   if v.returncode==0 and re.search(r'(?:Chrome|Chromium)\s+\d+',v.stdout):return s
  except (OSError,subprocess.SubprocessError):continue
 raise SystemExit('No supported Chromium executable found. Install Chromium or set CHROMIUM_BIN.')
def embed_fonts():
 if not shutil.which('fc-match'): return ''
 rules=[]
 for alias,names in [('ReportSerif',('Lora','Liberation Serif','DejaVu Serif')),('ReportSans',('IBM Plex Sans','Liberation Sans','DejaVu Sans'))]:
  family=None
  for name in names:
   result=subprocess.run(['fc-match','-f','%{family}',name],capture_output=True,text=True)
   if result.returncode==0 and name.lower() in result.stdout.lower():family=name;break
  if not family:continue
  for style,weight,italic in [('Regular',400,'normal'),('Bold',700,'normal'),('Italic',400,'italic'),('Bold Italic',700,'italic')]:
   path=Path(subprocess.check_output(['fc-match','-f','%{file}',f'{family}:style={style}'],text=True).strip())
   if not path.is_file() or path.suffix.lower() not in {'.ttf','.otf','.woff','.woff2'}:continue
   kind=path.suffix.lower().lstrip('.')
   encoded=base64.b64encode(path.read_bytes()).decode('ascii')
   rules.append(f'@font-face{{font-family:{alias};font-style:{italic};font-weight:{weight};src:url(data:font/{kind};base64,{encoded})}}')
 return '\n'.join(rules)
def parse_gfm(source):
 # Dollar amounts occur throughout this study. TeX math starts with an explicit delimiter in projects that need it.
 return subprocess.check_output(['pandoc','--from=gfm-tex_math_dollars-tex_math_gfm','--to=html5','--wrap=none',str(source)],encoding='utf-8')
def make_html(source,repo,branch,breaks,css,private=False):
 contents=parse_gfm(source)
 doc=html.fragment_fromstring(contents,create_parent='main')
 for im in doc.xpath('.//img'):
  old=im.get('src','');parts=urlsplit(old)
  if parts.scheme or parts.netloc: raise ValueError('Report figures must be reproducible local assets: '+old)
  f=(source.parent/parts.path).resolve()
  if (ROOT/'figures') in f.parents and f.parent.name!='print':
   light=ROOT/'figures/print'/f.name
   if not light.is_file():raise ValueError('Missing light chart '+f.name)
   f=light
  if not f.is_file():raise ValueError(f'Unresolved figure: {old}')
  mime={'.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg'}.get(f.suffix.lower())
  if mime is None:raise ValueError(f'Unsupported figure {f}')
  im.set('src','data:'+mime+';base64,'+base64.b64encode(f.read_bytes()).decode('ascii'))
  wrapper=im.getparent()
  if wrapper.tag=='p': wrapper.set('class','figure-wrap')
 for link in doc.xpath('.//a[@href]'):
  url=link.get('href');u=urlsplit(url)
  if u.scheme in {'http','https','mailto'} or (not u.path and u.fragment):continue
  if u.scheme or u.netloc:raise ValueError('Unsupported link '+url)
  route=(source.parent/u.path).resolve()
  if ROOT not in route.parents and route!=ROOT:raise ValueError('Link escapes repository '+url)
  if private:
   link.drop_tag()
   continue
  tree=route.is_dir() or u.path.endswith('/')
  rel=route.relative_to(ROOT).as_posix(); base=repo.rstrip('/')+('/tree/' if tree else '/blob/')+quote(branch,safe='/')+'/'+quote(rel,safe='/~')
  link.set('href',urlunsplit((*urlsplit(base)[:3],u.query,u.fragment)))
 if private:
  # A self-reference to the PDF and three other unlinked navigation labels
  # are less useful here than one explanation of the companion files.
  nav=next((p for p in doc.xpath('p') if 'Printable report' in p.text_content() and 'Research protocol' in p.text_content()),None)
  note=html.Element('p',{'class':'private-note'})
  note.text='Public sources are linked in this PDF. Open index.html in the companion ZIP for datasets, notebooks and supporting documents.'
  if nav is not None:doc.replace(nav,note)
  else:
   top=doc.find('h1');doc.insert(list(doc).index(top)+1 if top is not None else 0,note)
 for tbl in doc.xpath('.//table'):
  first=tbl.find('.//tr')
  if first is not None:tbl.set('data-cols',str(len(first.xpath('./th|./td'))))
 for p in doc.xpath('p'):
  t=' '.join(p.text_content().split())
  if t.lower().startswith(('figure 1.','figure 2.','figure 3.','figure 1 ','figure 2 ','figure 3 ','figure data','source data','plotted data','sources: ','source: ')):p.set('class','source-line')
  if len(p.xpath('./a'))>=3 and len(t.split())<55:p.set('class','print-links')
  if not t and not p.xpath('.//img'):doc.remove(p)
 # Keep each chart and its explanatory caption on the same printed page.
 for p in list(doc.xpath('p[img] | figure[img]')):
  nxt=p.getnext()
  if nxt is None or nxt.tag!='p' or not re.match(r'^Figure\s+\d+\.',nxt.text_content().strip(),re.I):continue
  fig=html.Element('figure',{'class':'report-figure'}); doc.replace(p,fig)
  for child in list(p):fig.append(child)
  nxt.tag='figcaption';nxt.attrib.pop('class',None);fig.append(nxt)
 # Use the actual README table caption in print. Keep it attached to its table.
 for table in doc.xpath('.//table'):
  prev=table.getprevious()
  if prev is not None and prev.tag=='p' and re.match(r'^Table [1-4]\.',prev.text_content().strip()):
   doc.remove(prev);prev.tag='caption';prev.attrib.clear();table.insert(0,prev)
 h1=doc.find('h1')
 if h1 is None:raise ValueError('The report needs a level one title')
 title=h1.text_content().strip()
 root=html.Element('main'); sec=etree.SubElement(root,'section',{'class':'front'})
 kicker=etree.SubElement(sec,'div',{'class':'kicker'});kicker.text='RESEARCH REPORT   /   ALBERTA'
 for el in list(doc):
  if el.tag=='h2':
   label=el.get('id') or re.sub(r'[^a-z0-9]+','-',el.text_content().lower()).strip('-')
   el.set('id',label)
   classes=(['standalone-section'] if label in breaks else [])+(['sources'] if label=='sources-and-replication' else [])
   sec=etree.SubElement(root,'section',{'class':' '.join(classes),'data-id':label})
  sec.append(el)
 return title,f'<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><title>{h.escape(title)}</title><style>{embed_fonts()}\n{css}</style></head><body>'+html.tostring(root,encoding='unicode',method='html')+'</body></html>'
def make_index(source,dest):
 if dest.parent!=ROOT or source.parent!=ROOT:raise ValueError('Offline HTML and its Markdown source must both sit at project root')
 doc=html.fragment_fromstring(parse_gfm(source),create_parent='main')
 t=doc.find('h1').text_content().strip()
 doc.set('id','report');doc.set('class','report')
 nav=etree.Element('nav',{'class':'contents','aria-label':'Contents'})
 etree.SubElement(nav,'p',{'class':'contents-title'}).text='Contents'
 ol=etree.SubElement(nav,'ul')
 for heading in doc.xpath('./h2'):
  txt=heading.text_content()
  a=etree.SubElement(etree.SubElement(ol,'li'),'a',{'href':'#'+heading.get('id')});a.text=txt
 for img in doc.xpath('.//img'):
  old=img.get('src');pic=html.Element('picture')
  f=(ROOT/old).resolve();light=ROOT/'figures'/'print'/f.name
  if not f.is_file():raise ValueError(f'Unresolved chart in offline HTML: {old}')
  if f.parent==ROOT/'figures' and light.is_file():
   img.getparent().replace(img,pic);etree.SubElement(pic,'source',{'media':'(prefers-color-scheme: dark)','srcset':old})
   img.set('src',light.relative_to(ROOT).as_posix());pic.append(img)
 for table in doc.xpath('.//table'):
  wrap=html.Element('div',{'class':'table-wrap','role':'region','aria-label':'Results table','tabindex':'0'})
  table.getparent().replace(table,wrap);wrap.append(table)
 # Keep all project links relative so the extracted directory can be moved.
 for link in doc.xpath('.//a[@href]'):
  u=urlsplit(link.get('href'))
  if not u.scheme and not u.netloc and u.path:
   if u.path.startswith('/') or '..' in Path(u.path).parts:raise ValueError('Nonportable project link in web index: '+u.path)
 style="""*{box-sizing:border-box}html{color-scheme:light dark;scroll-behavior:auto}body{--ink:#192838;--muted:#485e6c;--paper:#fff;--accent:#135c7c;--edge:#d7e1e4;--panel:#f2f6f7;margin:0;color:var(--ink);background:var(--paper);font:17px/1.6 Georgia,'Times New Roman',serif}.wrap{display:grid;grid-template-columns:minmax(145px,13.5rem) minmax(0,45rem);gap:3rem;align-items:start;justify-content:center;padding:2.4rem 2rem 4rem}.contents{position:sticky;top:1rem;font:14px/1.45 system-ui,sans-serif;color:var(--muted);border-top:2px solid var(--accent);padding-top:.45rem;}.contents-title{text-transform:uppercase;font-weight:bold;letter-spacing:.07em}.contents ul{padding:0;list-style:none}.contents{max-height:calc(100vh - 2rem);overflow:auto}.contents li{margin:.55rem 0}.report{min-width:0}h1,h2{line-height:1.16;letter-spacing:-.025em}h1{font-size:clamp(2.15rem,4.1vw,3.3rem);margin:.1rem 0 1rem}h2{font-size:1.85rem;margin:2.25rem 0 .7rem}a{color:var(--accent);text-underline-offset:.14em;overflow-wrap:break-word}p{margin:.65rem 0}img{width:100%;height:auto;display:block}.table-wrap{overflow:auto;margin:1.15rem 0}table{font:0.88rem/1.4 system-ui,sans-serif;border-collapse:collapse;width:100%;border-block:1px solid var(--edge)}th,td{padding:.48rem .55rem;text-align:left;border-bottom:1px solid var(--edge);vertical-align:top}thead,tr:nth-child(even){background:var(--panel)}li{margin:.45rem 0}code{font-size:.88em}.report>p:first-of-type,.report>p:nth-of-type(2){font:0.94rem/1.5 system-ui,sans-serif;color:var(--muted)}:focus-visible{outline:2px solid var(--accent);outline-offset:3px}@media(prefers-color-scheme:dark){body{--ink:#e5edf4;--muted:#a9bbc7;--paper:#0d1117;--accent:#74c8ef;--edge:#31414d;--panel:#17212b}}@media(max-width:850px){.wrap{display:flex;flex-direction:column;align-items:stretch;padding:1rem;gap:1.5rem}.report{width:100%;max-width:100%}.contents{position:static;width:100%}.contents{max-height:none}.contents ul{display:block}.contents li{margin:.15rem 0}}@media print{body{--ink:#111;--paper:#fff;--muted:#555;--edge:#ccc;--panel:#f4f4f4;--accent:#13495d;font-size:11pt}.contents{display:none}.wrap{display:block;padding:0}.table-wrap{overflow:visible}img,table{break-inside:avoid}}"""
 index='<!DOCTYPE html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+h.escape(t)+'</title><style>'+style+'</style></head><body><div class="wrap">'+html.tostring(nav,encoding='unicode',method='html')+html.tostring(doc,encoding='unicode',method='html')+'</div></body></html>'
 dest.write_text(index+'\n',encoding='utf8')
def verify_and_save(target,out,content):
 import pymupdf as pdf
 import hashlib
 body=html.fromstring(content)
 heads=body.xpath('//main//h1|//main//h2|//main//h3|//main//h4|//main//h5|//main//h6')
 expected_urls={a.get('href') for a in body.xpath('//a[@href]') if a.get('href').startswith(('https://','http://','mailto:'))}
 expected_figures=len(body.xpath('//img'))
 with pdf.open(target) as d:
  # Chromium sometimes discards a space at a visual line break in a bookmark.
  # Update only the outline object's Title to preserve tagged PDF and destinations.
  marks=d.get_toc(simple=False)
  if len(marks)==len(heads):
   for (level,title,page,dest),node in zip(marks,heads):
    wanted=' '.join(node.text_content().split())
    if int(node.tag[1])==level and wanted!=title:
     d.xref_set_key(dest['xref'],'Title',pdf.get_pdf_str(wanted))
  actual_urls={link['uri'] for page in d for link in page.get_links() if link.get('kind')==pdf.LINK_URI}
  lost=expected_urls-actual_urls
  if lost: raise ValueError('External links missing from PDF: '+', '.join(sorted(lost)))
  if any(s.startswith(('file:','javascript:','/')) for s in actual_urls):raise ValueError('Nonportable URL in PDF')
  counts=[len(page.get_image_info()) for page in d]
  if sum(counts)!=expected_figures:raise ValueError(f'Expected {expected_figures} figure placements, found {sum(counts)}')
  if any(not p.get_text().strip() for p in d):raise ValueError('Unexpected empty page')
  tmp=out.with_name(out.name+'.tmp'); d.save(tmp,garbage=0,deflate=True);tmp.replace(out)
 with pdf.open(out) as d:
  return dict(pages=len(d),bookmarks=len(d.get_toc()),figure_pages=[i+1 for i,n in enumerate(counts) if n],unique_clickable_urls=len(actual_urls),sha256=hashlib.sha256(out.read_bytes()).hexdigest())
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',default='README.md');p.add_argument('--output',default='output/edmonton-police-spending.pdf');p.add_argument('--branch',default=os.getenv('REPORT_GIT_REF',REF));p.add_argument('--repo',default=REPO);p.add_argument('--chrome');p.add_argument('--breaks',help='Optional comma-separated heading IDs for explicit print page breaks');p.add_argument('--work',default='work/pdf');p.add_argument('--private-review',action='store_true',help='Omit project-path links from the private review PDF');p.add_argument('--index',help='Optional portable web version in the project root, normally index.html')
 args=p.parse_args();src= repopath(args.source); out=repopath(args.output);work=repopath(args.work);work.mkdir(parents=True,exist_ok=True);out.parent.mkdir(parents=True,exist_ok=True)
 breaks=set(DEFAULT_BREAKS if args.breaks is None else [i.strip() for i in args.breaks.split(',') if i.strip()])
 title,content=make_html(src,args.repo,args.branch,breaks,(ROOT/'docs/styles/report-print.css').read_text(),args.private_review)
 report_html=work/'report-print.html';report_html.write_text(content,encoding='utf8')
 from playwright.sync_api import sync_playwright
 target=work/'rendered.pdf';target.unlink(missing_ok=True)
 with sync_playwright() as q:
  engine=browser(args.chrome,q.chromium.executable_path)
  b=q.chromium.launch(executable_path=engine,args=['--no-sandbox','--no-zygote','--disable-dev-shm-usage','--disable-gpu','--disable-setuid-sandbox'],timeout=30000)
  try:
   page=b.new_page()
   page.emulate_media(media='print')
   page.goto(report_html.as_uri(),wait_until='load',timeout=45000)
   page.evaluate("document.fonts.ready.then(()=>true)")
   if not page.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)"):
    raise RuntimeError('A figure did not load in the print layout')
   page.pdf(path=str(target),format='Letter',print_background=True,prefer_css_page_size=True,tagged=True,outline=True)
  finally:b.close()
 if not target.is_file() or target.read_bytes()[:5]!=b'%PDF-':raise RuntimeError('Missing PDF after rendering')
 summary=verify_and_save(target,out,content)
 import json,hashlib
 summary['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
 (work/'print-quality.json').write_text(json.dumps(summary,indent=2)+'\n')
 if args.index:
  make_index(src,repopath(args.index))
 print(str(out),json.dumps(summary))
if __name__=='__main__':main()
