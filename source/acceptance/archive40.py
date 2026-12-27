"""Build the compact before/after link set from the archived 4b5639af failures.
This helper never runs as part of a new product test. It stores only observed
failure links, checks input hashes and preserves the raw snapshots separately.
"""
from pathlib import Path
from collections import Counter
from PIL import Image
import argparse
from evidence import THIS,AUDIT,read,dump,sha
from checks import require
V40='4b5639afcae16c73'
V41='fb37c21bd6369d8c'
OLD_SAMPLE='66c55a3af7682ac8da2cc8a5b3524a101ce5b7abe40023c078fb7a092988f7ba'
def build_history():
    initial=read(THIS/'regressions.json')
    history=[h for h in initial if h.get('priorVersion')not in (V40,V41)]
    rows=[]
    for path,probe in [('r40/legacy-headings.json','step-pages'),('r40/review-sources.json','review-sources'),
                       ('r40-control/first-pen/lesson-touch.json','lesson-touch')]:
        file=AUDIT/path;data=read(file);stamp=data['versionAtStart']
        require(stamp==data['versionAtFinish']and stamp['build']==V40,'历史数据不属于指定版')
        for c in data['cases']:
            if c['conclusion']!='失败':continue
            d=c['actual'];k=c['id']
            row=dict(severity=c['severity'],probe=probe,id=k,former='失败',record=path,recordHash=sha(file),files=data['input'],priorVersion=V40)
            pic=c.get('evidence')
            if probe=='step-pages':
                broken=[x for x in d['steps']if x['no']in d['different']]
                require(broken,'历史故障缺少对应的步骤')
                code=k.split('/')[-1]
                row.update(title='顶栏没有切换到本步教材页',defect='旧版顶栏停留在 '+d['home']+'，选步后与当前题图出处不符。',observed=broken)
                if code in ('x5-mass','x5-numbering'):
                    row['title']='本步教材入口缺失，顶栏跳错页'
                    row['defect']+=' 图内显示本步页码，但没有本步跳转按钮。'
            elif probe=='review-sources':
                broken=[j for j in d['states']if j.get('misaligned')]
                row.update(title='讲评引用与原题页不同',defect='图内原题页已变，顶栏、分步文件与数据库仍引用 '+d['primary']+'。',observed=dict(steps=broken,clicked=d.get('clickBeforeReset')))
            else:
                saved=d['saved']
                row.update(title='首次收笔检查未通过',defect='一次采样仍处于书写状态，未采集该次事件序列。同文件未修改，重复检查和后续带事件记录的检查单列。无法据此判定原因。',observed={k:saved[k]for k in ('writing','hidden','gate','inert','opaque')})
            if pic and pic.endswith('.png'):
                src=file.parent/pic
                with Image.open(src)as im:
                    row['priorImage']=dict(archive=src.relative_to(AUDIT).as_posix(),sha256=sha(src),pixels=list(im.size))
            rows.append(row)
    require(Counter(r['probe']for r in rows)=={'step-pages':61,'review-sources':25,'lesson-touch':1},'故障基线发生变化')
    require(sum(len(r['observed'])for r in rows if r['probe']=='step-pages')==156,'顶栏故障步数不符')
    require(sum(len(r['observed']['steps'])for r in rows if r['probe']=='review-sources')==97,'讲评故障步数不符')
    # The same lesson bytes were retested with pointer traces. Keep the
    # original uninstrumented observation and link both exact failures.
    first=next(h for h in rows if h['probe']=='lesson-touch')
    rows.remove(first)
    for key in ('lesson-touch','pen-repeat'):
        f=AUDIT/'r41'/(key+'.json');data=read(f)
        require(data['versionAtStart']['build']==V41 and data['input']['dist/examples/polarity.html']==OLD_SAMPLE,'旧样课或版本不符')
        c,=[x for x in data['cases']if x['conclusion']=='失败']
        act=c['actual'];events=[v for v in act['events']if v['target']=='pen']
        require([v['name']for v in events].count('click')==1 and [v['name']for v in events].count('pointerup')==2,'触控证据没有显示点击遗漏')
        obs=dict(events=events,threeFramesAfterTap=act['threeFramesAfterTap'],followUp=act['exception'])
        if key=='lesson-touch':obs['firstObservation']=first
        src=f.parent/c['evidence']
        with Image.open(src)as im:
            pic=dict(archive=src.relative_to(AUDIT).as_posix(),sha256=sha(src),pixels=list(im.size))
        rows.append(dict(severity='P1',probe=key,id=c['id'],former='失败',record='r41/'+f.name,recordHash=sha(f),files=data['input'],
            priorVersion=V41,priorImage=pic,title='示范课收笔未生效',observed=obs,
            defect='同一课程版本的早期样课文件 66c55a3a。第 4 页甲烷，划线后点收笔，按钮收到按下和抬起，却未收到点击。3.5 秒后仍在书写。'))
    # Separate injected failures from the two naturally observed failures.
    file=AUDIT/'r41'/'pen-noclick.json';data=read(file)
    require(data['input']['dist/examples/polarity.html']==OLD_SAMPLE and len(data['cases'])==2,'点击缺失反例没有校准')
    for c in data['cases']:
        require(c['conclusion']=='失败'and c['actual']['injected'],'未真正触发点击缺失')
        src=file.parent/c['evidence']
        with Image.open(src)as im:
            pic=dict(archive=src.relative_to(AUDIT).as_posix(),sha256=sha(src),pixels=list(im.size))
        rows.append(dict(severity='P1',probe='pen-noclick',id=c['id'],former='失败',record='r41/'+file.name,recordHash=sha(file),files=data['input'],
            priorVersion=V41,priorImage=pic,title='模拟遗漏兼容点击',observed=c['actual'],
            defect='人为故障注入。旧样课 66c55a3a 的画笔收到按下和抬起。在捕获阶段拦下兼容点击，收笔失效。'))
    tags=[(h['probe'],h['id'])for h in history+rows]
    require(len(tags)==len(set(tags)),'历史记录重复')
    return history+rows

def pack_previous(pack):
    base=AUDIT/'r40'
    control=AUDIT/'r40-control'
    files=[base/(n+'.json')for n in ('step-pages','legacy-headings','review-sources','lesson-touch','lesson-layout','media')]
    files+=[control/(k+'.json')for k in ('lesson-touch','source-click','sandbox')]
    files+=[control/'sandbox.py',control/'lesson_touch.py']
    files+=[control/t/f for t in ('first-pen','repeat-pen','context-offline')for f in ('lesson-touch.json','lesson_touch.py')]
    files+=[control/'scripts'/f for f in ('media.py','step_pages.py','review_sources.py')]
    for folder in [base/'legacy-headings',base/'step-pages',base/'review-sources',control/'source-click',control/'first-pen'/'lesson-touch']:
        files.extend(sorted(folder.glob('*.png')))
    snap=AUDIT/'freeze'/'stage40-release'/'freeze.json';files.append(snap)
    before=AUDIT/'r41'
    files+=[before/(n+'.json')for n in ('lesson-touch','pen-repeat','pen-guards','app-pen','app-fast','pen-noclick')]
    files+=[AUDIT/'freeze'/'stage41-release'/'freeze.json']
    for n in ('lesson-touch','pen-repeat','pen-noclick'):
        files.extend(sorted((before/n).glob('*.png')))
    files.extend(sorted((AUDIT/'r41-control'/'scripts').glob('*.py')))
    hashes={}
    for f in files:
        key=f.relative_to(AUDIT).as_posix();hashes[key]=sha(f)
        pack.write(f,'before/'+key)
    for h in read(THIS/'regressions.json'):
        if h.get('priorVersion')not in (V40,V41):continue
        require(hashes[h['record']]==h['recordHash'],'旧版结论摘要不符')
        if 'priorImage'in h:
            pic=h['priorImage'];require(hashes[pic['archive']]==pic['sha256'],'旧版截图更改')
    pack.writestr('before/SHA256SUMS.txt',''.join(d+'  '+name+'\n'for name,d in sorted(hashes.items())))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--save-history',action='store_true')
    args=p.parse_args();rows=build_history()
    if args.save_history:dump(THIS/'regressions.json',rows)
    print('historical findings',len(rows))
