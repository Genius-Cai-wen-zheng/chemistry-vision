"""Read the visible symbol canvas and compare with an independently placed glyph mask.
One public toolbar action toggles the layer. The reference canvas is unattached and
receives no product state. Its text comes only from the GLB and the viewing parameters.
"""
from probe import *
from replay import read,write

CAPTURE="""async ()=>{
 const tick=()=>new Promise(r=>requestAnimationFrame(()=>r()));
 const label=()=>document.querySelector('[data-act="mv:labels"]');
 if(!label()||label().classList.contains('chosen')||document.querySelector('[data-act="clearPick"]'))throw Error('not clear');
 label().click();await tick();await tick();
 let c=document.querySelector('#scene0 .overlay');
 let result={png:c.toDataURL('image/png').split(',')[1],size:[c.width,c.height]};
 label().click();await tick();await tick();
 const empty=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
 let n=0;for(let i=3;i<empty.length;i+=4)if(empty[i])n++;
 result.afterClear=n;
 return result;
}"""
REFERENCE="""([w,h,labels])=>{
 const c=document.createElement('canvas');c.width=w;c.height=h;
 const ctx=c.getContext('2d');
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='white';
 const output={};
 for(const kind of ['visible','rod','ball']){
   ctx.clearRect(0,0,w,h);
   for(const r of labels){
     if(r.state!==kind)continue;
     ctx.font='bold '+r.size+'px "Segoe UI",Arial,sans-serif';
     ctx.fillText(r.symbol,r.x,r.y);
   }
   output[kind]=c.toDataURL('image/png').split(',')[1];
 }
 return output;
}"""
def prediction(path,spec,step,w,h):
    doc,_=parse(path)
    children=doc['nodes'][0]['children']
    a,b,R,nr,eye,s=angles(spec,w,h,step)
    foot=project(a,eye)
    centres=foot*[s,-s]+[w/2,h/2]
    u,v=rays(foot,eye,a,b[:nr])
    labels=[]
    for k,(x,y) in enumerate(centres):
        sphere=int(u[k].argmin())
        rod=int(v[k].argmin())
        state='rod' if v[k,rod]<u[k,sphere] else ('visible' if sphere==k else 'ball')
        glyph,index=doc['nodes'][children[k]]['name'].rsplit(' ',1)
        assert int(index)==k+1 and glyph==MODELS[path]['positions'][k][0]
        radius=a[k,3]*s/(1-a[k,2]/eye)
        cap=25*min(2,max(1,min(w/1140,h/640)))
        size=min(cap,max(12,radius*min(.8,2.9/len(glyph))))
        labels.append(dict(atom=k+1,symbol=glyph,x=float(x),y=float(y),size=float(size),state=state,
                           front=(rod if state=='rod' else sphere)+1,depth=float(a[k,2])))
    labels.sort(key=lambda o:o['depth'])
    return labels

def metrics(img,reference,labels):
    actual=img>=128
    expected=reference['visible']
    blocked=reference['rod']&~expected
    hidden=reference['ball']&~expected
    primary=int(np.count_nonzero(actual!=expected))
    return dict(visibleLabels=sum(v['state']=='visible'for v in labels),byRod=sum(v['state']=='rod'for v in labels),
                bySphere=sum(v['state']=='ball'for v in labels),
                visiblePixels=int(expected.sum()),observedPixels=int(actual.sum()),binaryMismatch=primary,
                rodOnlyPixels=int(blocked.sum()),rodLeaks=int((blocked&actual).sum()),
                sphereOnlyPixels=int(hidden.sum()),sphereLeaks=int((hidden&actual).sum()))

def capture(page,folder,tag,path,spec,step,W,H):
    predicted=prediction(path,spec,step,W,H)
    raw=page.evaluate(CAPTURE)
    assert raw['size']==[W,H]
    buf,alpha=decode(raw['png'])
    ref=page.evaluate(REFERENCE,[W,H,predicted])
    masks={k:decode(val)[1]>=128 for k,val in ref.items()}
    measures=metrics(alpha,masks,predicted)
    saved=tag+'-symbols.png'
    (folder/saved).write_bytes(buf)
    print('symbols',tag,measures['visibleLabels'],measures['byRod'],measures['bySphere'],'differences',measures['binaryMismatch'],'cleared',raw['afterClear'],flush=True)
    return dict(file=saved,sha256=rhash(buf),id=path,step=step,size=[W,H],cfg=list(spec['cfg']),
                labels=predicted,afterClear=raw['afterClear'],masks={k:compact(v.ravel())for k,v in masks.items()},stats=measures)

def audit_file(root,rec,colours):
    path=rec['id'];W,H=rec['size']
    buf=(root/rec['file']).read_bytes()
    assert rhash(buf)==rec['sha256']
    alpha=decode(base64.b64encode(buf))[1]
    assert list(alpha.shape)==[H,W]
    spec=dict(base=geometry(path),cfg=tuple(rec['cfg']))
    predicted=prediction(path,spec,rec['step'],W,H)
    assert len(predicted)==len(rec['labels'])
    for l,r in zip(predicted,rec['labels']):
        for k in ('atom','symbol','state','front'):assert l[k]==r[k]
        for k in ('x','y','size','depth'):assert abs(l[k]-r[k])<1e-8
    ref={k:uncompact(v,W*H).reshape((H,W))for k,v in rec['masks'].items()}
    new=metrics(alpha,ref,predicted)
    assert new==rec['stats'] and new['visiblePixels']>0
    assert not rec['afterClear']
    assert not new['rodLeaks'] and not new['sphereLeaks'],(path,new)
    calibrated=colours[rec['file']]
    assert calibrated['id']==path and calibrated['sha256']==rec['sha256'] and calibrated['whiteMaskReplay']
    assert calibrated['whiteMaskMismatch']==new['binaryMismatch']
    coloured={k:uncompact(v,W*H).reshape((H,W))for k,v in calibrated['masks'].items()}
    assert int(np.sum(coloured['visible']!=ref['visible']))==calibrated['changedByFill']
    checked=metrics(alpha,coloured,predicted)
    assert not checked['rodLeaks'] and not checked['sphereLeaks']
    assert checked['binaryMismatch']==calibrated['wrongAfterFill']==0,(path,checked)
    checked['whiteMaskMismatch']=new['binaryMismatch']
    checked['changedByFill']=calibrated['changedByFill']
    checked['rgbaMismatchPixels']=calibrated['rgbaMismatchPixels']
    new=checked
    if path=='lab/mol/C60' and rec['step']==0:
        target=next(v for v in predicted if v['atom']==58)
        assert target['state']=='rod' and target['front']==40
    return new
def run():
    root=OUT/'axis';all_modes={}
    control=read(OUT/'glyph-reference.json')
    assert control['offline'] and not control['requests'] and control['nice']>=7
    for mode in ('software','gpu'):
        data=read(root/(mode+'.json'))
        checked=[];ids=set()
        for r in data['cases']+data['occlusion']:
            obs=r.get('symbols')
            if not obs:continue
            if 'config'in r:
                assert obs['id']==r['config']['path'] and obs['cfg']==[*r['config']['drag'],False] and obs['step']==1
            else:
                assert obs['id']==r['id']and obs['cfg']==list(config(r['id'])) and obs['step']==r['turn']
            stats=audit_file(root,obs,control['records'])
            ids.add(obs['id'])
            checked.append(dict(id=obs['id'],step=obs['step'],file=obs['file'],stats=stats))
        assert len(checked)>=7 and 'lab/mol/C60'in ids
        totals={k:sum(c['stats'][k]for c in checked)for k in checked[0]['stats']}
        all_modes[mode]=dict(objects=len(ids),frames=len(checked),totals=totals,evidence=checked)
        print('symbol visibility',mode,len(checked),totals)
    write(OUT/'symbol-visibility.json',all_modes)
if __name__=='__main__':run()
