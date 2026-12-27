"""Check local references and prepare or verify a relative-path digest list."""
import sys,hashlib,json,re
from pathlib import Path
from html.parser import HTMLParser
base=Path(__file__).resolve().parent
manifest=base/'manifest.json'
class Gallery(HTMLParser):
    images=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='img':
            self.images+=1
            assert a['alt'].strip()
        for key in ('href','src'):
            if key in a:
                target=Path(a[key]);assert not target.is_absolute() and '..' not in target.parts
                assert (base/target).is_file(),str(target)
def inventory():
    if (base/'.scratch').exists():raise RuntimeError('finish browser sessions first')
    rows=[];size=0
    for p in sorted(base.rglob('*')):
        if p.is_dir() or p==manifest or p.relative_to(base).parts[0] in ('pilot','__pycache__'):continue
        assert not p.is_symlink()
        name=p.relative_to(base).as_posix()
        raw=p.read_bytes()
        if p.suffix!='.png':
            text=raw.decode()
            forbidden=['/'+'workspace'+'/', '/'+'home'+'/', '/'+'Users'+'/', '/'+'tmp'+'/', '/'+'usr'+'/bin/']
            assert all(substr not in text for substr in forbidden),name
            if p.suffix=='.md':
                for link in re.findall(r'\]\(([^)]+)\)',text):assert (base/link).is_file(),link
            if p.suffix=='.html':
                gallery=Gallery();gallery.feed(text);assert gallery.images>50
            if p.suffix=='.json':json.loads(text)
            if p.suffix=='.jsonl':
                for line in text.splitlines():json.loads(line)
        size+=len(raw)
        rows.append([name,len(raw),hashlib.sha256(raw).hexdigest()])
    assert size<600*10**6 and sum(r[0].endswith('.png') for r in rows)<260
    return dict(bytes=size,count=len(rows),pngs=sum(r[0].endswith('.png')for r in rows),files=rows)
if __name__=='__main__':
    current=inventory()
    if '--write' in sys.argv:
        manifest.write_text(json.dumps(current,ensure_ascii=False,indent=1))
    else:
        assert json.loads(manifest.read_text())==current
    print('verified',current['count'],'files',current['pngs'],'PNG',current['bytes'],'bytes')
