"""Check the shipped teacher form and export an unconfirmed desktop record for auditing."""
from screen import Screen
from evidence import cmdline,DIST,Evidence,read,dump
from field import evaluate,stamp_path,IDS,PENDING
from checks import require
from copy import deepcopy

def run(o):
    stamp=stamp_path();e=Evidence('field-export',o.out,[DIST/'app.js',DIST/'app.css',stamp])
    examples=[]
    with Screen(e) as s:
        def export(name):
            path=s.out/(name+'.json')
            with s.p.expect_download() as slot:s.tap('rhExport')
            slot.value.save_as(path)
            log=read(path);result=evaluate(log,read(stamp))
            dump(s.out/(name+'-audit.json'),result)
            return log,result
        s.route('rehearsal',wait=False);s.p.wait_for_selector('#rhDevice')
        s.snapshot('new');s.tap('rhStart');s.wait_route('lab/mol/H2O')
        s.tap('go:rehearsal');s.tap('rhGo:2')
        # No hardware box is checked. Even a user tapping the optimistic option
        # must leave this item unconfirmed in the exported desktop record.
        s.p.locator('#rhActual').fill('仅桌面模拟，未在希沃真机操作')
        s.tap('rhResult:1');a,r=export('unconfirmed')
        expected=(set(c['id']for c in a['cases'])==set(IDS) and a['hardwareConfirmed'] is False
                  and all(c['conclusion']==PENDING for c in a['cases']) and not r['invalid']
                  and a['conclusion']==r['conclusion']==PENDING and not any(a.get(k)for k in ('model','os','resolution','screenResponseMs','offlineColdStartMs')))
        e.record('rehearsal/default','未确认现场硬件时，即使点按通过也导出八项待实机验证。',r,expected,'P0',
             '打开 #rehearsal，开始演练，返回第二项点「通过」后导出。',s.snapshot('pending'))
        s.tap('rhResult:2');b,r=export('synthetic-failure')
        e.record('rehearsal/explicit-failure','模拟选定的失败应在导出时保留。',r,
             r['reportedFailures']==['TOUCH'] and b['conclusion']==r['conclusion']=='失败','P0',
             '同一桌面测试，选择第二项失败后导出。这是故意注入的标记。',s.snapshot('marked-failure'))
    for description,key,val,kind in [('重复项目','cases',a['cases']+[a['cases'][0]],'invalid'),
            ('版本不匹配','build','other','pending'),('往返次数与页面不符','switchCount',20,'pending'),
            ('额外触摸','touchCount',9000,'invalid'),('空实际测量','frameP95Ms',None,'pending')]:
        x=deepcopy(a);x[key]=val;result=evaluate(x,read(stamp))
        tests={'重复项目':'重复','版本不匹配':'版本不同','往返次数与页面不符':'可重建','额外触摸':'超过','空实际测量':'METRICS'}
        e.record('field-check/'+description,'检查器不授予真机通过，并识别 '+description,result[kind],
            any(tests[description] in v for v in result[kind]) and result['conclusion']!='通过','P0')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
