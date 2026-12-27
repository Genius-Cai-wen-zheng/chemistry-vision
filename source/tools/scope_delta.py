"""Verify that the reader and retrieval patch did not change teaching assets.

Compare archived manifests and optionally verify the new content on disk. The
release/binary and manifest hashes here refer to files, not to Git revisions.
"""
from pathlib import Path
import argparse,hashlib,json
from collections import Counter
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('baseline',type=Path)
    ap.add_argument('candidate',type=Path)
    ap.add_argument('--app',type=Path)
    ap.add_argument('--out',type=Path,default=Path('work/scope-delta.json'))
    args=ap.parse_args()
    a,b=[json.loads(p.read_bytes())for p in (args.baseline,args.candidate)]
    assert set(a)==set(b)=={'files','format','version','binaries','payload'}
    assert (a['format'],a['version'])==(b['format'],b['version'])
    def diff(key):
        assert set(a[key])==set(b[key])
        return {k:{'before':a[key][k],'after':v}for k,v in b[key].items() if v!=a[key][k]}
    out=dict(baseline=sha(args.baseline),candidate=sha(args.candidate),
             changes={k:diff(k) for k in ['files','binaries','payload']})
    changes=out['changes']
    assert set(changes['files'])=={'app.css','app.js','data/scope.json'}
    assert set(changes['payload'])=={'payload/viewer-01.zip','payload/viewer-02.zip'}
    assert len(changes['binaries'])==6
    files=b['files']
    kept={k:v for k,v in files.items()if a['files'][k]==v}
    out['total']=len(files)
    out['same']=len(kept)
    out['identicalExtensions']=dict(Counter(Path(k).suffix for k in kept))
    out['samples']={k:kept[k]for k in ['data/library.json','data/chemistry.sqlite','data/stage.html',
        'data/models.json','examples/polarity.html','examples/powerpoint.zip','examples/plan.docx']}
    out['payloadTotal']=len(b['payload'])
    out['payloadSame']=len(b['payload'])-len(changes['payload'])
    assert out['same']==17212 and out['total']==17215
    if args.app:
        # Do not infer hit counts from the presence of raw files. Cross-link
        # the publisher catalog to the exact files and re-read their bytes.
        for key,value in files.items():
            path=args.app/key
            assert path.resolve().is_relative_to(args.app.resolve())
            assert sha(path)==value,key
        db=json.loads((args.app/'data/library.json').read_bytes())
        kinds=Counter()
        linked=set()
        models={a['id']:a for a in db['assets']}
        pairs=0
        for asset in db['assets']:
            for ext in ['mp4','glb']:
                if ext not in asset['formats']:continue
                if ext=='glb' and asset.get('parts'):
                    # Side-by-side exports contain two independent GLB files.
                    assert len(asset['parts'])==len(set(asset['parts']))==2
                    for part in asset['parts']:
                        obj=models[part]
                        assert not obj.get('parts') and ext in obj['formats']
                        assert 'data/media/'+obj['key']+'.glb' in kept
                    pairs+=1
                    continue
                file='data/media/'+asset['key']+'.'+ext
                assert file in kept and file not in linked
                linked.add(file)
                kinds[asset['id'].split('/')[0]+'/'+ext]+=1
        assert linked=={k for k in files if k.endswith(('.mp4','.glb'))}
        assert kinds=={'lab/glb':438,'lab/mp4':653,'demos/mp4':10}
        assert pairs==208
        out.update(diskVerified=len(files),linkedUnchanged=dict(kinds),linkedPairs=pairs)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
    print(out['same'],'of',out['total'],'identical files,',out['payloadSame'],'of',out['payloadTotal'],
          'identical volumes,',out.get('diskVerified',0),'files re-hashed')
if __name__=='__main__':main()
