"""Repeat the interruption case with passive timestamps and direct browser touch transfer.
Playwright's high-level tap may return after all animation callbacks have finished on a loaded host.
"""
from pathlib import Path
import argparse,os,sys
sys.path.insert(0,str(Path.cwd()/'acceptance'))
o=argparse.ArgumentParser();o.add_argument('--root',type=Path,required=True);o.add_argument('--name',default='angles-contact')
o.add_argument('--dist',type=Path);o.add_argument('--seed',default='angles-gpu')
o=o.parse_args()
os.environ['CHEM_DIST']=str(o.dist or o.root/'runtime/dist')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from evidence import Evidence,read,dump,sha,DIST
from screen import Screen
from readouts import tap
MONITOR="""(()=>{
 const times=[];window._observedRotation=()=>times.slice()
 const busy=()=>Boolean(document.querySelector('#angleTools [aria-busy="true"]'))
 let box=document.querySelector('#angleTools')
 new MutationObserver(changes=>{for(const r of changes)times.push({type:'aria-busy',target:r.target.dataset.act,busy:busy(),old:r.oldValue,t:performance.now()})})
   .observe(box,{attributes:true,attributeOldValue:true,attributeFilter:['aria-busy'],subtree:true})
 for(let type of ['pointerdown','pointerup','pointermove','pointercancel','click','keydown','lostpointercapture']){
    document.addEventListener(type,e=>times.push({type,target:e.target.closest('[data-act]')?.dataset.act||e.target.closest('.viewport')?.id||e.target.tagName,
       x:e.clientX,y:e.clientY,busy:busy(),t:performance.now(),trusted:e.isTrusted}),{capture:true,passive:true})
 }
})()"""
def test(s,e,engine,method,seed):
    stage='转动中接管';d={'mode':engine,'input':method}
    tag=engine+'-interruption-'+method
    steps='点水分子测量，按 2→1→3 选点。'+('用触控启动侧视' if method=='tap'else'让侧视按钮获得焦点并按回车')+'，立即在画布上按下拖动，松手后观察并转回。'
    goal='转动中能接管。松手后停止，读数不变，转回和清除可用。'
    out=True
    try:
        if not s.p.url.endswith('#lab/mol/H2O'):s.route('lab/mol/H2O')
        else:s.tap('mv:reset')
        s.settle(4);s.tap('mv:measure');s.settle(4)
        cx,cy,cw,ch=s.area('#scene0 canvas:first-child')
        d['uv']=[[.5+x*min(cw,ch)/cw,.5+y*min(cw,ch)/ch]for x,y in seed['norm']]
        d['points']=[tap(s,0,p)for p in d['uv']]
        d['before']=s.view()
        assert '104.5°' in d['points'][-1]['result'],'未成功选中三个原子'
        s.p.evaluate(MONITOR)
        x,y,w,h=s.area();bx,by,_,_=s.area('[data-act="angleLook:side"]')
        if method=='tap':
            s.touch('Start',[(1,bx,by)]);s.touch('End')
        else:
            s.p.locator('[data-act="angleLook:side"]').focus()
            s.p.keyboard.down('Enter')
        s.touch('Start',[(2,x,y)])
        for k in (1,2,3,4):s.touch('Move',[(2,x+.035*w*k,y-.03*h*k)])
        s.touch('End')
        if method!='tap':s.p.keyboard.up('Enter')
        s.settle(4)
        d['after']=s.view()
        d['timeline']=tl=s.p.evaluate('_observedRotation()')
        d['activeOnContact']=any(t['type']=='pointerdown'and t.get('trusted')and t['target']=='scene0'and t['busy']for t in tl)
        d['released']=any(t['type']=='lostpointercapture'and t.get('trusted')and t['target']=='scene0'for t in tl)
        d['angleAfter']=s.p.locator('#measured').inner_text()
        d['screenshot']=s.snapshot(tag+'-manual')
        s.p.wait_for_timeout(675);s.settle(4)
        d['settled']=s.view()
        assert '104.5°' in d['angleAfter']and d['released'],'读数改变或捕获未释放'
        assert d['after']['hash']==d['settled']['hash'],'松手后仍在转动'
        assert not s.p.locator('#angleTools [aria-busy="true"]').count(),'过渡一直未结束'
        s.tap('angleLook:back')
        s.p.wait_for_function('()=>!document.querySelector("#angleTools [aria-busy=true]")')
        s.settle(5);d['back']=s.view()
        assert d['before']['hash']==d['back']['hash'],'转回未恢复原视角'
        s.tap('clearPick');s.settle(3)
        assert not s.p.locator('#angleTools').is_visible(),'清除后仍有按钮'
        if not d['activeOnContact']:
            d['failure']='拖动开始前未观测到转动中状态。未形成打断条件。'
            out='未触发'
    except Exception as err:
        d['failure']=str(err).replace(str(Path.cwd()),'.')[:240];out=False
        d['screenshot']=s.snapshot(tag+'-failed')
    e.record(tag,goal,d,out,'P1',steps,d['screenshot'])
    print(tag,out,d.get('activeOnContact'),d.get('failure',''),flush=True)
def run():
    out=o.root/'supplement';assert not (out/(o.name+'.json')).exists()
    seed=out/(o.seed+'.json');q=read(seed)
    e=Evidence(o.name,out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json'])
    assert q['versionAtStart']==e.data['versionAtStart']
    e.data.update(scriptSHA=sha(Path(__file__)),seedFile=sha(seed),seed=o.seed,command='python -B replay/angle_contact.py --root work/seewo-audit/suite50',sessions=[])
    for engine in ('Canvas','WebGL'):
        with Screen(e,engine=engine,size=(1024,600))as s:
            for method in ('tap','key'):
                test(s,e,engine,method,next(c['actual']for c in q['cases']if c['id']=='H2O'))
        e.data['sessions'].append({'engine':engine,'network':e.data['network'],'browser':e.data['browser'],'flags':e.data['flags']})
        dump(out/(o.name+'-progress.json'),e.data)
    e.save()
if __name__=='__main__':run()
