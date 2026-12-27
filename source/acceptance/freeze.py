"""Freeze a version while the staging tree is still being built.
By default only browser code, source and indexes are copied. --geometry adds GLB only. --study adds local
textbooks, instructional resources, database, GLB and step graphics. --full
also includes videos and other files in the delivery data folder. Copies only enter work/seewo-audit.
"""
import argparse,shutil,shlex,os,sys
from evidence import BASE,DIST,SRC,AUDIT,sha,dump,read

def snapshot(out,study=False,full=False,reuse=None,geometry=False):
    out=out.resolve()
    if not out.is_relative_to(AUDIT/'freeze') or DIST!=BASE/'dist' or SRC!=BASE/'src':
        raise ValueError('只能从原目录创建独立冻结版本，请先 unset CHEM_SRC CHEM_DIST')
    if reuse:
        reuse=(AUDIT/'freeze'/reuse).resolve()
        if reuse==out or reuse.parent!=AUDIT/'freeze' or not (reuse/'freeze.json').is_file():
            raise ValueError('共享来源限已经独立冻结的同级目录')
    files=[DIST/'app.js',DIST/'app.css',DIST/'index.html',DIST/'data/library.json',DIST/'data/models.json',BASE/'work/build/scene-version.json']
    for folder in [DIST/'fonts',DIST/'data/fonts',SRC]:
        files.extend(f for f in folder.rglob('*')if f.is_file())
    if geometry:
        files.extend((DIST/'data/media').glob('*.glb'))
    if study or full:
        files.extend([DIST/'data/chemistry.sqlite',DIST/'data/stage.html'])
        for folder in [DIST/'books',DIST/'pages',DIST/'previews']:
            files.extend(f for f in folder.rglob('*')if f.is_file())
        files.extend(f for f in (DIST/'data/media').iterdir()if f.is_file()and (full or f.name.endswith(('.steps.json','.svg','.glb','.webp'))))
    if full:
        # Only distribution assets and generated launchers. Never copy a
        # teacher's documents, class notes or personal material folders.
        files.extend(f for f in (DIST/'data').rglob('*')if f.is_file() and not f.is_relative_to(DIST/'data/media'))
        files.extend(DIST/'examples'/name for name in ('polarity.html','powerpoint.zip','plan.docx','preview.pdf'))
        files.extend(DIST.glob('*.cmd'))
        if (DIST/'chemview.exe').is_file():files.append(DIST/'chemview.exe')
        if not os.access(BASE/'work/chemview',os.X_OK):raise ValueError('完整导出检查需先准备可执行的 work/chemview')
        files.append(BASE/'work/chemview')
    files=list(dict.fromkeys(files))
    before={f.relative_to(BASE).as_posix():sha(f) for f in files}
    for f in files:
        target=out/f.relative_to(BASE)
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.is_file() and sha(target)==before[f.relative_to(BASE).as_posix()]:continue
        if target.exists():raise FileExistsError('有其他版本，请用新目录 '+str(target))
        # Never link to the live application. Only immutable previous audit
        # copies whose digest has been independently verified may be shared.
        prior=reuse/f.relative_to(BASE) if reuse else None
        if prior and prior.is_file() and not prior.is_symlink() and sha(prior)==before[f.relative_to(BASE).as_posix()]:
            os.link(prior,target)
        else:shutil.copy(f,target)
    if any(sha(BASE/k)!=v or sha(out/k)!=v for k,v in before.items()):raise ValueError('归档时版本变更，换目录重试')
    meta=read(out/'work/build/scene-version.json')
    if not all(meta[k] in (out/'dist/app.js').read_text() for k in ('build','sceneVersion')):
        raise ValueError('程序与版本号不同，等待当前构建完成')
    if study or full:
        import sqlite3
        with sqlite3.connect((out/'dist/data/chemistry.sqlite').as_uri()+'?mode=ro',uri=True)as conn:
            db=dict(conn.execute('select * from metadata'))
        for what in ['library','models']:
            if before['dist/data/'+what+'.json']!=db[what+'_sha256']:raise ValueError('SQLite 与 JSON 版本不一致，待完整同步')
    dump(out/'freeze.json',dict(version=meta,files=before,scope='full' if full else 'study' if study else 'geometry' if geometry else 'UI'))
    return out,meta

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('name',nargs='?')
    p.add_argument('--reuse',help='只读复用另一个已冻结目录内校验值相同的文件，绝不链接动态构建。')
    g=p.add_mutually_exclusive_group();g.add_argument('--geometry',action='store_true');g.add_argument('--study',action='store_true');g.add_argument('--full',action='store_true')
    o=p.parse_args();suffix='-full'if o.full else '-study'if o.study else '-geometry'if o.geometry else ''
    out,meta=snapshot(AUDIT/'freeze'/(o.name or sha(DIST/'app.js')[:16]+suffix),o.study,o.full,o.reuse,o.geometry)
    print('export CHEM_SRC='+shlex.quote(str(out/'src'))+' CHEM_DIST='+shlex.quote(str(out/'dist')))
    print('#',meta)
