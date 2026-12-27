"""Acquire only the public NIST pages named in the data. No classroom data leaves the machine."""
from urllib.parse import urlsplit,parse_qs
import json, re, time, subprocess, sys, hashlib
from pathlib import Path
from lxml import html
from checks import require, BASIS

DOMAIN='https://cccbdb.nist.gov/exp2x.asp?casno='

def reference(cas,charge=0):
    require(re.fullmatch(r'[0-9]{4,10}',cas) and charge==0,'CAS 或电荷不支持')
    return DOMAIN+cas+'&charge=0'

def read_nist(path):
    doc = html.parse(str(path))
    require('CCCBDB listing of experimental data' in doc.xpath('string(//title)'), 'NIST 源页不可识别')
    q = '//span[normalize-space(.)="Cartesians"]'
    coords=[]
    for tr in doc.xpath(q+'/following::table[1]//tr[td]'):
        t=[x.text_content().strip() for x in tr.xpath('td')]
        if len(t)==4:
            coords.append([re.sub('[0-9]+$','',t[0]), *map(float,t[1:])])
    # Capture table as printed rather than deriving "experimental" distances from fitted xyz.
    rows = []
    for tr in doc.xpath('//table[.//th[contains(text(),"Value") or contains(text(),"Parameter")]]//tr[td]'):
        t=[' '.join(x.text_content().split()) for x in tr.xpath('td')]
        if len(t)>=8 and re.fullmatch('[a-z][A-Za-z0-9()+_-]{1,12}',t[0]):
            rows.append(t)
    return dict(atoms=coords,internal=rows,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def fetch(models, root):
    root.mkdir(parents=True,exist_ok=True)
    cases = {x[5] for x in BASIS.values()}
    cases.update(parse_qs(urlsplit(m['url']).query)['casno'][0] for m in models if m['source'].startswith('NIST'))
    failed={}
    for cas in sorted(cases):
        url = reference(cas)
        target = root/(cas+'.html')
        if not target.exists():
            time.sleep(1.1)
            tmp = target.with_suffix('.part')
            proc = subprocess.run(['curl','-sSfL','--max-time','28','--retry','1',url,'-o',str(tmp)],capture_output=True)
            if proc.returncode:
                failed[cas] = proc.stderr.decode()
                print('unavailable',cas,failed[cas],flush=True)
                continue
            tmp.rename(target)
        info=read_nist(target)
        print(cas,len(info['atoms']),len(info['internal']),flush=True)
    if failed: raise SystemExit('未能获取 '+str(failed))

if __name__=='__main__':
    fetch(json.loads(Path('src/models.json').read_text()),Path(sys.argv[1] if len(sys.argv)>1 else 'work/seewo-audit/nist'))
