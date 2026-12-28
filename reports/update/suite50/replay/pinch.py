"""Check whether an existing finger continued without any fresh touchdown.

The protocol's input IDs and the browser's PointerEvent IDs need not coincide.
Identify each finger by its side on entry. Track the DOM IDs from start to finish.
"""
import csv,io,json,math,collections,hashlib
from pathlib import Path
from zipfile import ZipFile

def analyze(events,requested=2):
    assert requested in (1,2)
    assert events and all(x['trusted']and x['kind']=='touch' for x in events)
    assert all(y['at']>=x['at']for x,y in zip(events,events[1:]))
    stream=[x for x in events if x['type']in ('pointerdown','pointerup','pointermove','pointercancel')]
    assert all(q['type']!='pointercancel'for q in stream)
    starts=[x for x in stream if x['type']=='pointerdown']
    left,right=sorted(starts[:2],key=lambda x:x['x'])
    assert left['x']<right['x'] and left['id']!=right['id']
    sides=(left['id'],right['id'])
    first=next(i for i,t in enumerate(stream)if t['type']=='pointerup')
    before=stream[:first];up=stream[first];after=stream[first+1:]
    assert len([t for t in before if t['type']=='pointerdown'])==2
    assert {v['id']for v in before if v['type']=='pointermove'}==set(sides)
    assert up['id']==sides[requested-1] and len(after)
    survivor=sides[2-requested]
    active=set();captured=set();captureLog=[]
    for index,t in enumerate(events):
        typ,i=t['type'],t['id']
        if typ=='pointerdown':
            assert i not in active
            active.add(i)
        elif typ=='gotpointercapture':
            assert i in active
            captured.add(i);captureLog.append(['capture',i])
        elif typ=='lostpointercapture':
            assert i in captured
            captured.remove(i);captureLog.append(['release',i])
        elif typ in ('pointerup','pointermove'):
            assert i in active
            if typ=='pointerup':active.remove(i)
    assert not active and not captured
    assert {i for op,i in captureLog if op=='capture'}>={left['id'],right['id']}
    moves=[t for t in after if t['type']=='pointermove']
    fresh=[t['id'] for t in after if t['type']=='pointerdown']
    upLast=[t['id'] for t in after if t['type']=='pointerup']
    continued=(not fresh and len(starts)==2 and after[0]['type']=='pointermove' and len(moves)>=2
        and all(t['id']==survivor and t['id']!=up['id'] for t in moves) and upLast==[survivor])
    stride=None
    if continued:
        last=next(v for v in reversed(before)if v['type']=='pointermove'and v['id']==survivor)
        stride=math.dist((last['x'],last['y']),(moves[0]['x'],moves[0]['y']))
        assert 3.5<=stride<=4.5
    return dict(left=left['id'],right=right['id'],firstUp=up['id'],remaining=survivor,
        firstAfter=after[0]['type'],idsMovingAfterUp=[t['id']for t in moves],freshDowns=fresh,
        finalUp=upLast,firstDeltaCss=stride,continued=continued,capture= captureLog,
        sequence=' '.join(t['type'].removeprefix('pointer')+str(t['id']) for t in stream))

def primary(get):
    tests=[]
    for engine in ['auto','canvas','webgl']:
        for compact in (False,True):
            group=('inline-gestures-' if compact else 'touch-')+engine
            src='raw/'+group+'.json';q=get(src)
            key='compact/lab/mol/H2O/NH3'if compact else 'TOUCH/pinch-to-drag'
            c=next(c for c in q['cases'] if c['id']==key);d=c['actual']
            a=analyze(d['events'],2)
            assert a['continued'],(src,a)
            z=d['zoom'];l=d['oneLeft' if compact else 'oneFingerLeft']
            if not compact:z=[z];l=[l]
            assert all(m['hash']==n['hash']and m['pixels']==n['pixels']for m,n in zip(z,l))
            tests.append(dict(group=group,source=src,case=key,version=q['versionAtStart'],browser=q['browser'],
                route='compact/lab/mol/H2O/NH3'if compact else'lab/mol/H2O',expected='原指继续',scope='原触控项目',upCdp=2,moveCdp=1,**a))
    assert len({v['version']['build']for v in tests})==1
    return tests
def collect(get):
    core=primary(get);supp=[]
    for mode in ('auto','canvas','webgl'):
        group='pinch-'+mode
        source='supplement/'+group+'.json';p=get(source)
        assert p['versionAtStart']==p['versionAtFinish']==core[0]['version']
        assert not any(p['network'][k]for k in ('external','failed','pageErrors'))
        assert len(p['cases'])==4
        for c in p['cases']:
            d=c['actual'];up,move=d['upCdp'],d['moveCdp']
            check=analyze(d['events'],up)
            assert check==d['observed'] and up!=0 and move!=0
            assert check['continued']==(up!=move)
            if up==move:assert check['freshDowns']
            supp.append(dict(group=group,source=source,case=c['id'],version=p['versionAtStart'],
                browser=p['browser'],route='lab/mol/H2O',expected='原指继续' if up!=move else '拒绝续拖结论',
                scope='补测' if up!=move else '诊断反例',upCdp=up,moveCdp=move,**check))
    counts=collections.Counter(q['scope']for q in core+supp)
    return dict(counts=dict(counts),rows=core+supp)
def sheet(data):
    buf=io.StringIO();w=csv.writer(buf)
    w.writerow(['用途','批次','资源','原始记录','项目 ID','Chromium','CDP End 指号','CDP 下个 Move 指号','预期','原左指 DOM ID','原右指 DOM ID','先抬起 DOM ID','应保留 DOM ID','后续 Move','新 Down','末段 Up','首次续拖 CSS px','判定','DOM 事件序列'])
    for v in data['rows']:
        r=[v[k]for k in ('scope','group','route','source','case','browser','upCdp','moveCdp','expected','left','right','firstUp','remaining','idsMovingAfterUp','freshDowns','finalUp','firstDeltaCss')]
        w.writerow(r+['原指继续'if v['continued']else '拒绝续拖结论',v['sequence']])
    return buf.getvalue().encode('utf-8-sig')
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--evidence',type=Path,required=True);ap.add_argument('--primary-only',action='store_true')
    a=ap.parse_args();src=a.evidence
    op=primary if a.primary_only else collect
    if src.is_dir():v=op(lambda n:json.loads((src/n).read_text()))
    else:
        with ZipFile(src)as z:v=op(lambda n:json.loads(z.read(n)))
    print(json.dumps(v if a.primary_only else v['counts'],ensure_ascii=False,indent=1))
