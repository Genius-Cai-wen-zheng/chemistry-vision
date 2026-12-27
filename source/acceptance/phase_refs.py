"""Optional refresh of the local NIST Chemistry WebBook phase-change reference table."""
import argparse,re,subprocess
from pathlib import Path
from lxml import html
from evidence import AUDIT,sha,dump
from checks import require

ORGANICS={'106978':'Butane','1120214':'Undecane','629505':'Tridecane','593497':'Heptacosane',
 '630035':'Nonacosane','71432':'Benzene','106423':'p-Xylene','106945':'Propane, 1-bromo-'}
def parse(path,cas):
    tree=html.fromstring(path.read_bytes(),parser=html.HTMLParser(encoding='utf8'))
    name=tree.xpath('//title/text()')[0]
    require(name==ORGANICS[cas],'CAS 页面与目标不符 '+cas)
    output={'name':name,'rawSha256':sha(path),'source':url(cas)}
    for key in ('fus','boil'):
        rows=tree.xpath('//tr[td[1]/sub[text()="'+key+'"]][starts-with(normalize-space(td[1]),"T")][td[3]="K"]')
        if not rows and key=='boil' and cas=='593497':continue
        values=[]
        for row in rows:
            fields=[' '.join(v.text_content().split()) for v in row.xpath('./td')]
            value=fields[1].split('±')
            values.append(dict(kelvin=float(value[0]),uncertainty=float(value[1])if len(value)>1 else None,
                         method=fields[3],reference=fields[4],averaged=int(re.search(r'Average of (\d+)',fields[5])[1])if fields[5].startswith('Average of ') else None))
        require(values,'无可用物性值 '+cas+' '+key)
        output[key]=values
    return output
def url(cas):return 'https://webbook.nist.gov/cgi/cbook.cgi?ID=C'+cas+'&Units=SI&Mask=4'
def run(o):
    o.cache.mkdir(parents=True,exist_ok=True)
    values={}
    for key in ORGANICS:
        path=o.cache/(key+'.html')
        if not path.exists():
            subprocess.run(['curl','--fail','--location','--retry','2','--max-time','45','--silent','--show-error',url(key),'--output',str(path)],check=True)
        values[key]=parse(path,key)
    if o.output.exists():raise FileExistsError(o.output)
    dump(o.output,values)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,default=AUDIT/'phases')
    p.add_argument('--output',type=Path,default=AUDIT/'phases.json')
    run(p.parse_args())
