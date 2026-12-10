#!/usr/bin/env python3
"""Extract bounded, reviewable EPS fiscal cells. Optional --cache DIR takes the original files listed in SOURCES."""
import argparse,csv,hashlib,re,subprocess,tempfile
from pathlib import Path
from urllib.request import Request,urlopen
from lxml import html

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/spending'; META=ROOT/'data/metadata/spending'
COE='https://www.edmonton.ca/sites/default/files/public-files/assets/PDF/'
EPC='https://edmontonpolicecommission.com/wp-content/uploads/'
SOURCES={
'gov2005':('2004-gov-audit.pdf',COE+'04131_EPS_Governance_Final_Report.pdf','Edmonton Police Governance Audit, Table of Total Operating Expenditures, printed p. 11 / PDF p. 13'),
'council2006':('councilfacts.pdf','https://webdocs.edmonton.ca/occtopusdocs/Public/Complete/Reports/CC/Elected-1995/2006-12-05/2006CBP033%20-%20Attachment%20I.pdf','Council 2007 Budget Questions, question 07-241; PDF p. 168'),
'budget2008':('2006-2008-approved.pdf',COE+'2008_Approved_Budget_original.pdf','2008 Approved Budget, Tax-supported Operations: Approved Expenditure Summary, PDF p. 44'),
'auditor2012':('auditor2012.pdf',COE+'11334_EPS_Payroll_Audit.pdf','Edmonton Police Service Payroll Audit, Table 1, printed p. 3 / PDF p. 8'),
'cska2022':('cska2022.pdf',EPC+'2024/08/Police-Budgeting-Final-Report_June-2022-002.pdf','CSKA/MNP Police Budgeting Review, table 1 and Appendix D; printed pp. 16, 70–71 / PDF pp. 20, 74–75'),
'epc2019q4':('epc2019q4.pdf',EPC+'2024/08/EPC_2019_q4_report-to-the-community_Finalweb.pdf','EPC Q4 2019 Report to the Community, EPS Financials, PDF p. 9'),
'epc2020q4':('epc2020q4.pdf',EPC+'2024/08/EPC_2020_Q4_report-to-the-community_V2.pdf','EPC Q4 2020 Report to the Community, EPS Financials, PDF p. 14'),
'eps2022':('2022-single.pdf','https://www.epsannualreport.ca/wp-content/uploads/2025/05/EPS-AnnualReport-2022-Web-1.pdf','EPS Annual Report 2022, Financial Summary: EPS Operating Budget, printed p. 44 / PDF p. 46'),
'eps2022alt':('2022-commission.pdf',EPC+'2024/08/2022-EPS-Annual-Report.pdf','EPS Annual Report 2022, Commission copy, Financial Summary: EPS Operating Budget, PDF p. 24'),
'eps2024':('eps2024.html','https://2024.epsannualreport.ca/','EPS Annual Report 2024, Financial Summary: EPS Operating Budget (HTML)'),
'eps2024pdf':('eps2024pdf.pdf',EPC+'2025/05/EPS-annual-report-2024-web.pdf','EPS Annual Report 2024, Financial Summary: EPS Operating Budget, PDF p. 27'),
'eps2025variance':('eps2025variance.pdf',EPC+'2025/12/6.2.1-Edmonton-Police-Service-Budget-Variance-for-the-Period-Ending-December-31-2025.pdf','EPS Finance Branch December 2025 Budget Variance, attachment I, PDF p. 3, 2024 and 2025 Year-to-Date Actual'),
'eps2025':('eps2025.html','https://2025.epsannualreport.ca/','EPS Annual Report 2025, Financial Summary: EPS Operating Budget (HTML)')}
def get(url):
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 (Edmonton research)'}),timeout=120) as f: return f.read()
def write(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,list(rows[0]),lineterminator='\n');out.writeheader();out.writerows(rows)
def nums(s):
    return re.findall(r'(?<![\w.])\(?[0-9][0-9,]*(?:\.\d+)?\)?(?![\w.])',s)
def line(p,pattern):
    return next(l.strip() for l in p.splitlines() if re.match(pattern,l.strip()))
def extract(cache):
    records=[];manifest=[]
    for source,(name,url,title) in SOURCES.items():
        with tempfile.TemporaryDirectory() as t:
            path=cache/name if cache else Path(t)/name
            if not cache:path.write_bytes(get(url))
            b=path.read_bytes()
            manifest.append(dict(source_id=source,original_filename=name,source_url=url,title_locator=title,sha256=hashlib.sha256(b).hexdigest(),size_bytes=len(b)))
            def page(i):
                return subprocess.run(['pdftotext','-q','-layout','-f',str(i),'-l',str(i),str(path),'-'],capture_output=True,check=True).stdout.decode()
            def add(loc,yr,field,status,txt,mult=1000,absolute=False):
                records.append(dict(source_id=source,page_or_section=loc,year=yr,measure=field,status=status,original_text=txt,unit_multiplier=mult,absolute_expense_convention=int(absolute)))
            if source=='gov2005':
                p=page(13);assert '1999' in p and '2005' in p and 'Budget' in p
                for key,pat in [('historical_eps','Police Service '),('historical_commission','Police Commission '),('historical_program','Edmonton Policing ')]:
                    vals=nums(line(p,pat)); assert len(vals)==7
                    for i,y in enumerate(range(1999,2005)):
                        add('13; '+pat.strip(),y,key,'actual',vals[i])
            elif source=='council2006':
                p=page(168);assert '2005' in p and 'Actual' in p
                for key,pat in [('historical_commission','Police Commission'),('historical_program',r'\$\s+217,674')]:
                    vals=nums(line(p,pat));assert len(vals)==7
                    for i,y in enumerate(range(2005,2000,-1),2): add('168; '+('Police Commission' if key=='historical_commission' else 'Unlabelled total row'),y,key,'actual',vals[i])
            elif source=='budget2008':
                p=page(44); assert 'Approved Expenditure Summary' in p and '2006' in p
                add('44; Police Service / 2006 Actual',2006,'historical_summary','actual',nums(line(p,r'Police Service '))[0])
            elif source=='auditor2012':
                p=page(8);assert '2007' in p and '2011' in p and 'Budget' in p
                for field,pat in [('gross','Total Expenditures'),('personnel','Total Personnel Expenses'),('revenue','Total Revenues'),('net_levy','Tax Levy')]:
                    v=nums(line(p,pat));assert len(v)==5
                    for i,y in enumerate(range(2007,2011)):add('8; '+pat,y,field,'actual',v[i],absolute=field!='revenue')
            elif source=='cska2022':
                for pg,field,stat,titlepart in [(75,'gross','actual','Actual Gross Expenditures'),(74,'gross','budget','Budget Gross Expenditures'),(20,'net_levy','budget','Municipal contributions')]:
                    p=page(pg);assert titlepart in p and '2010' in p and '2020' in p
                    vals=nums(line(p,r'Edmonton\s+\$?\d'));assert len(vals)==12,vals
                    for i,y in enumerate(range(2010,2021)):add(f'{pg}; {titlepart} / Edmonton',y,field,stat,vals[i],1)
            elif source in ('epc2019q4','epc2020q4'):
                pg=9 if source=='epc2019q4' else 14;y=int(source[3:7]);p=page(pg);assert 'EPS FINANCIALS' in p and str(y)+' YEAR-TO-DATE' in p
                for key,pat in [('gross','EXPENSE '),('personnel','Personnel '),('nonpersonnel','Non-Personnel '),('revenue','REVENUE '),('net_levy','NET POSITION ')]:
                    v=nums(line(p,pat));add(f'{pg}; EPS Financials / {pat.strip()} / Actual',y,key,'actual',v[1])
            elif source=='eps2025variance':
                p=page(3);assert '2024 Year to Date' in p and '2025 Year to Date' in p
                for field,label in [('gross','Total Expense'),('salary_benefits','Salary and benefits (Note 4)'),('internal_overtime','EPS Overtime (Note 5a)'),('external_overtime','External Overtime (Note 5b)')]:
                    r=line(p,re.escape(label));values=r[len(label):].split()
                    assert len(values)==12,values
                    for yr,offset in [(2024,4),(2025,8)]:
                        add('3; '+label+' / annual Actual',yr,field,'actual',values[offset+1])
            elif source in ('eps2022','eps2022alt','eps2024pdf'):
                pg={'eps2022':46,'eps2022alt':24,'eps2024pdf':27}[source];p=page(pg)
                assert 'Financial Summary' in p.title() and 'Total Expense' in p,(name,pg)
                first=2023 if source=='eps2024pdf' else 2021
                assert str(first) in p and str(first+1) in p
                fields={'gross':'Total Expense ','personnel':'Personnel ','revenue':'Total Revenue ','grants':'Provincial Grants ','net_levy':'Net Position ','before_adj':'Position before Adjustments '}
                for key,pat in fields.items():
                    l=line(p,re.escape(pat)); vals=nums(l[len(pat):])
                    assert len(vals)>=4,(source,key,l)
                    for i,st in enumerate(('budget','actual','budget','actual')):
                        add(f'{pg}; {pat.strip()}',first+i//2,key,st,vals[i])
            else:
                doc=html.fromstring(b)
                table=next(t for t in doc.xpath('//table') if 'Total Expense' in ' '.join(t.itertext()) and 'Personnel' in ' '.join(t.itertext()))
                for script in table.xpath('.//script'):script.getparent().remove(script)
                rows=[[' '.join(c.text_content().split()) for c in tr.xpath('th|td')] for tr in table.xpath('.//tr')]
                heads=[re.fullmatch(r'(Budget|Actual)\s*(\d{4})',v).groups() for v in rows[0][1:]]
                for field,label in [('gross','Total Expense'),('personnel','Personnel'),('revenue','Total Revenue'),('grants','Provincial Grants'),('net_levy','Net Position (Tax Levy Funding)'),('before_adj','Position before Adjustments'),('reserve','Transfer to/(from) EPS Operating Reserve')]:
                    r=next(r for r in rows if r[0].startswith(label))
                    for (status,year),v in zip(heads,r[1:],strict=True):
                        if v.strip() not in ['','-']:add('Financial Summary / '+label,int(year),field,status.lower(),v)
                # Subtotal row has four numeric cells and a blank stub. No reaggregation needed.
                vals=next(r[1:] for r in rows if r[0]=='' and len(r)==5 and all(v.strip() for v in r[1:]))
                for (st,year),v in zip(heads,vals):add('Financial Summary / Non-Personnel subtotal',int(year),'nonpersonnel',st.lower(),v)
    write(RAW/'eps_fiscal_cells.csv',records);write(META/'eps_manifest.csv',manifest)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cache',type=Path);args=p.parse_args();extract(args.cache)
