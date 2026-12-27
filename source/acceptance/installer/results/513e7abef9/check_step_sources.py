"""Compare packaged reference fields across all explore steps; read in memory only."""
from pathlib import Path
from contextlib import closing
import argparse, hashlib, json, sqlite3, zipfile

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    args=parser.parse_args()
    repo=args.repo.resolve()
    manifest=(repo/'distribution.json').read_bytes()
    if hashlib.sha256(manifest).hexdigest()!=args.sha256:
        raise ValueError('Manifest hash mismatch')
    spec=json.loads(manifest)
    def load(archive, name):
        value=archive.read(name)
        if hashlib.sha256(value).hexdigest()!=spec['files'][name]:
            raise ValueError('Hash mismatch in '+name)
        return value
    dbname='data/chemistry.sqlite'
    raw=None
    for part in spec['payload']:
        with zipfile.ZipFile(repo/part) as z:
            if dbname in z.namelist():
                raw=load(z,dbname)
                break
    with closing(sqlite3.connect(':memory:')) as db:
        db.deserialize(raw)
        db.execute('PRAGMA query_only=ON')
        states={}
        query="""
          SELECT v.id, v.asset_key, v.source, v.frame_count, s.seq, s.source, p.book, p.paper, p.pdf, b.printed_offset, b.pages
            FROM states AS s
            LEFT JOIN visuals AS v ON s.visual=v.id
            LEFT JOIN pages AS p ON s.source=p.source
            LEFT JOIN books AS b ON b.book=p.book
           WHERE s.visual LIKE 'explore/%' ORDER BY s.visual, s.seq
        """
        related=set(db.execute('SELECT visual, source FROM visual_sources'))
        cross=[]
        seen=0
        for key,asset,primary,count,n,src,book,paper,pdf,offset,total in db.execute(query):
            name='data/media/'+asset+'.steps.json'
            series=states.setdefault(name,[])
            if not (n==len(series)+1 and n<=count and src==f'B{book}-P{paper}' and pdf==paper+offset and 1<=pdf<=total and (key,src) in related):
                raise ValueError(f'SQL source mismatch in {key}@{n}')
            series.append(src)
            if src!=primary:
                cross.append(dict(asset=key,step=n,primary=primary,source=src,pdf=pdf))
            seen+=1
    remaining=set(states)
    for part in spec['payload']:
        with zipfile.ZipFile(repo/part) as z:
            for name in remaining.intersection(z.namelist()):
                steps=json.loads(load(z,name))
                if [step.get('source') for step in steps]!=states[name]:
                    raise ValueError('Source mismatch in '+name)
                remaining.remove(name)
    if remaining or not seen or not cross:
        raise ValueError('Missing assets, steps or references')
    print(json.dumps(dict(manifest=args.sha256, visualCount=len(states), stepCount=seen, crossPageVisualCount=len({x['asset'] for x in cross}), crossPageStepCount=len(cross), matched=True, details=cross),ensure_ascii=False,indent=2))
if __name__=='__main__':
    main()
