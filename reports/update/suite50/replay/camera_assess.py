"""Explain why individual early warning records were retained or replaced.
Compute disposition from paired raw observations, with no product status for a missing measurement.
"""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,html,io,json,csv,math
def build(raw):
    indexed={(group,r['id']):r for group,z in raw.items()for r in z['cases']}
    roles=[];final=Counter();unresolved=[];excluded=Counter();rangeChecks={};timelines={};classroom=[];kept=[]
    def replacement(g,k,x):
        if g=='angles-gpu'and k=='interrupt':
            return ('高层触摸调用返回时已经结束转动，尚未满足打断条件。','angles-contact')
        if g=='angles-transition'and raw[g]['versionAtStart']['build']=='69350c6f0f146867':
            return ('探针坐标制式错误，未选中要求的三点，不能据此判定产品。','angles-contact')
        if g=='angles-fragments'and 'angles-sites'in raw:
            return ('初轮未强制验证球体命中，Mg 的两个点位偏离球心。改用当前绘制程序的矩阵并检查粒子序号。','angles-sites')
        if g=='angles-cpu'and k.startswith('3840x')and x['conclusion']=='失败':
            return ('初轮以行框和内容高度差作为裁切预警。复查加入文本实际范围和各级裁切边界。','angles-4k')
        if g=='angles-files'and x['conclusion']=='失败'and x['actual'].get('layoutIssues'):
            return ('Firefox 初轮出现行框高度预警。复查实际文本范围和各级裁切边界。','angles-firefox')
        if g=='angles-4k'and ('angles-cpu',k)in indexed and indexed['angles-cpu',k]['conclusion']=='通过':
            return ('复查的相邻正例，保留首次结果，避免重复计数。','angles-cpu')
        if g=='angles-firefox'and ('angles-files',k)in indexed and indexed['angles-files',k]['conclusion']=='通过':
            return ('复查的相邻正例，保留首次结果，避免重复计数。','angles-files')
        return None
    for (g,k),c in indexed.items():
        d=c['actual'];op=replacement(g,k,c)
        why='';alt='';state=c['conclusion'];role='本轮实测'
        if op:
            why,alt=op
            if alt in raw:
                assert alt=='angles-contact'or (alt,k)in indexed
                role='辅助留档'
                if alt not in ('angles-contact','angles-files')and indexed[alt,k]['conclusion']=='通过':
                    if alt in ('angles-4k','angles-firefox'):
                        q=indexed[alt,k]['actual']
                        assert q['labels']==d['labels']and q['worldAngleDeg']==d['worldAngleDeg']
                        assert q['environment']['viewport']==d['environment']['viewport']
                        clips=[]
                        for step in ('selected','front','side','back'):
                            old=d[step];new=q[step]
                            assert old['text']==new['text']and old['layout']['text']==new['layout']['text']
                            v=new['range'];assert not v['bad']
                            x,y,w,h=v['range'];px,py,pw,ph=v['layers'][1]['box']
                            assert v['layers'][1]['tag']=='measured'
                            # CSS glyph bounding ranges can exceed the line box. Verify
                            # both clipping ancestors and the actual readout background.
                            insets=[x-px,px+pw-x-w,y-py,py+ph-y-h]
                            assert min(insets)>=-1
                            clips.append(dict(state=step,marginCSS=insets,source=q[step].get('screenshot')))
                        rangeChecks[g+'/'+k]=dict(recheck=alt,states=clips)
                excluded[g]+=1
            else:role='待复核';unresolved.append(g+'/'+k)
        elif state=='未触发':
            why='浏览器事件没有落在转动窗口内。';role='未触发';unresolved.append(g+'/'+k)
        else:
            if g in ('angles-contact','angles-transition')and d.get('activeOnContact'):
                hits=[v for v in d['timeline'] if v['type']=='pointerdown'and v.get('trusted')and v['target']=='scene0'and v['busy']]
                assert hits
                timings=[t['t']for t in d['timeline'] if t['type']=='aria-busy'and t['busy']]
                assert timings
                timelines[k]=dict(firstActive=min(timings),contact=hits[0]['t'],browserDelayMs=hits[0]['t']-min(timings),released=d['released'],backMatches=d.get('back',{}).get('hash')==d['before']['hash'])
            if state=='失败':why=d.get('failure','见原始记录')
            if k.endswith('/hint'):classroom.append(dict(group=g,key=k,outcome=state,text=d.get('text','')))
            kept.append((g,k));final[c['severity']+'/'+state]+=1
        roles.append(dict(group=g,id=k,role=role,severity=c['severity'],outcome=state,explanation=why,paired=alt))
    from focus_index import recompute
    return dict(focus=recompute(indexed,kept),rows=roles,actual=dict(final),auxiliary=dict(excluded),unverified=unresolved,
         rangeChecks=rangeChecks,timelines=timelines,hints=classroom,primaryRecords=len(kept))
def export(decisions):
    buf=io.StringIO();w=csv.writer(buf)
    w.writerow(('检查组','资源编号','严重度','初次结论','本次采用范围','原因或实测问题','对照批次'))
    for q in decisions['rows']:w.writerow([q[k]for k in ('group','id','severity','outcome','role','explanation','paired')])
    return buf.getvalue().encode('utf-8-sig')
def note(a):
    active=sum(a['actual'].values());excluded=sum(a['auxiliary'].values())
    bad=sum(n for k,n in a['actual'].items()if k.endswith('/失败'))
    missing=len(a['unverified']);n=len(a['timelines'])
    text=(f'本次采用 {active} 条直接观测，其中 {bad} 条失败。另有 {excluded} 条早期记录或相邻复查作为旁证，{missing} 条待复核或未触发。'
          f'捕获 {n} 次在转动进行中真实浏览器指针按下。原始批次和复查批次均保留。')
    if a['rangeChecks']:
        text+='尺寸警告涉及的文字已按实际范围复核，复验前后读数相同，且未触及任何裁切边界。'
    return text
