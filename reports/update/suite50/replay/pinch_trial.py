"""Exercise both legitimate ways to lift one of two fingers and two invalid test sequences."""
from pathlib import Path
import argparse,os,sys
sys.path.insert(0,str(Path.cwd()/'acceptance'))
a=argparse.ArgumentParser()
a.add_argument('--root',type=Path,required=True)
a.add_argument('--mode',choices=['Auto','Canvas','WebGL'],required=True)
o=a.parse_args();os.environ['CHEM_DIST']=str(o.root/'runtime/dist')
from evidence import Evidence,DIST,sha,dump
from screen import Screen
from pinch import analyze

def run(s,e,up,move):
    original=up!=move
    k=f'{o.mode}-end{up}-move{move}';status=False
    d=dict(route='lab/mol/H2O',upCdp=up,moveCdp=move,commands=[],control=not original)
    want=('保留的一指继续，抬手和小幅移动不突跳，松手停止，复位后还原。'if original else
          '再使用刚抬起的触点编号时，识别新的按下，拒绝据此证明双指转单指。')
    steps=f'断网打开水，复位。左指 1、右指 2 各从中心外 50 px 扩到 58 px。End 传 {up}，接下来 Move 传 {move}，先移动 4 px 再斜拖。结束全部触点并复位。'
    proof=None
    def send(action,points):
        d['commands'].append(dict(action='touch'+action,points=points))
        s.touch(action,points);s.settle(2)
    def pair(tag):d[tag]=s.view();return d[tag]
    try:
        s.tap('mv:reset');s.settle(4);base=pair('base')
        assert base['engine']==s.engine and base['preference']==s.preference
        x,y,w,h=s.area();x,y=round(x),round(y)
        d['canvas']=[x,y,w,h]
        s.events(True)
        a,b=(1,x-50,y),(2,x+50,y)
        send('Start',[a]);send('Start',[a,b])
        a,b=(1,x-58,y),(2,x+58,y)
        send('Move',[a,b]);v=pair('zoom')
        send('End',[(a,b)[up-1]]);left=pair('oneLeft')
        sign=1 if move==2 else -1
        send('Move',[(move,x+sign*54,y)]);u=pair('nudge4')
        send('Move',[(move,x+sign*25,y+22)]);send('End',[])
        z=pair('dragged');s.settle(4);end=pair('rest')
        d['events']=s.events(True)
        proof=s.snapshot(k);d['screenshot']=proof
        d['observed']=obs=analyze(d['events'],up)
        assert obs['continued']==original
        if original:
            assert v['pixels']>base['pixels']*1.22 and left['hash']==v['hash']
            assert z['hash']!=u['hash'] and max(abs(u[t]-v[t])for t in ('x0','y0','x1','y1'))<=10
            assert z['hash']==end['hash']
        else:assert obs['freshDowns']and obs['firstAfter']=='pointerdown'
        assert s.p.url.endswith('#lab/mol/H2O')
        s.tap('mv:reset');s.settle(4);reset=pair('reset')
        assert reset['hash']==base['hash'] and not s.errors
        status=True
    except Exception as ex:
        d['failure']=f'{type(ex).__name__} {ex}'.replace(str(Path.cwd()),'.')[:380]
        if 'events'not in d:d['events']=s.events(True)
        if proof is None:proof=s.snapshot(k+'-error')
        try:s.touch('Cancel')
        except Exception:pass
    e.record(k,want,d,status,'P1' if original else 'P2',steps,proof)
    print(k,status,d.get('observed',{}).get('sequence'),d.get('failure',''),flush=True)
    dump(e.out/(e.name+'-progress.json'),e.data)
def main():
    stem='pinch-'+o.mode.lower();out=o.root/'supplement'
    assert not(out/(stem+'.json')).exists()
    e=Evidence(stem,out,[DIST/'app.js',DIST/'app.css',DIST/'data/models.json'])
    e.data.update(scriptSHA=sha(Path(__file__)),analysisSHA=sha(Path(__file__).with_name('pinch.py')),
        command='python -B replay/pinch_trial.py --root "$D" --mode '+o.mode)
    with Screen(e,engine=o.mode,size=(1024,600))as s:
        s.route('lab/mol/H2O');s.settle(4)
        for up,move in ((2,1),(1,2),(2,2),(1,1)):run(s,e,up,move)
    e.save()
if __name__=='__main__':main()
