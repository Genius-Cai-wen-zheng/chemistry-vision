"""Audit a real exported rehearsal log. This program never certifies hardware or signs off a classroom."""
from datetime import datetime
from pathlib import Path
from collections import Counter
import argparse,hashlib,json,math,re,sys
from evidence import BASE,DIST,read,sha,dump

IDS={'OFFLINE':'P0','TOUCH':'P1','BUTTONS':'P1','FULLSCREEN':'P1','LASTROW':'P1','STABILITY':'P0','METRICS':'P2','TEACH':'P0'}
PENDING='待实机验证'
EXPECTED={'lab/mol/H2O','lab/mol/H2O/NH3','lab/mol/C6H6','demos/ions','demos/motion'}
def filled(x):
    return isinstance(x,str) and x.strip() and x.strip().lower() not in ('unknown','null','n/a','待填写','待验证','未知','未测','待实机验证','无','-','?','？')
def pos(x):
    return type(x) in (int,float) and 0<x<=1e12 and math.isfinite(x)
def integer(x):
    return type(x) is int and x>=0
def timestamp(x):
    try:
        v=datetime.fromisoformat(x)
        return v.timestamp() if v.tzinfo else None
    except (TypeError,ValueError,OverflowError):return None
def stamp_path():
    for f in [DIST.parent/'work/build/scene-version.json',BASE/'work/build/scene-version.json']:
        if f.is_file():return f
    return None
def evaluate(log,stamp=None,proof_dir=None):
    if not isinstance(log,dict) or log.get('format')!='chemistry-vision.rehearsal/v1':
        raise ValueError('需要从「希沃课堂演练」导出的 v1 JSON 文件')
    invalid=[];waiting=[];warnings=[]
    out={'scope':'检查导出记录和附件索引。代码不能证明现场设备、视频真实性、手感与后排可读性，需由独立验收人对照原件。'}
    files={}
    if proof_dir:
        proof_dir=Path(proof_dir).resolve()
        if not proof_dir.is_dir():raise ValueError('现场证据目录不存在')
        files={p.name:p for p in proof_dir.rglob('*') if p.is_file() and not p.is_symlink()
               and p.resolve().is_relative_to(proof_dir) and p.suffix.lower() in ('.mp4','.mkv','.mov','.webm','.png','.jpg','.jpeg','.pdf','.heic','.webp','.csv','.txt')}
    def absent(k):
        if not filled(log.get(k)):waiting.append(k+' 缺失或占位')
    for k in ('version','build','sceneVersion','model','os','browser','resolution','osScale','viewport'):absent(k)
    if stamp:
        for k in ['version','build','sceneVersion']:
            if log.get(k)!=stamp.get(k):waiting.append(k+' 与本次复验版本不同，需保留现场原版本另验')
    else:waiting.append('无可对照的构建版本')
    if log.get('hardwareConfirmed') is not True:waiting.append('未声明已在实际教室的希沃设备上操作')
    for k in ('resolution','viewport'):
        if filled(log.get(k)) and not re.search(r'[1-9]\d{2,4}\s*[×xX*]\s*[1-9]\d{2,4}',log[k]):waiting.append(k+' 需宽×高')
    if filled(log.get('osScale')) and not re.search(r'\d',log['osScale']):waiting.append('系统缩放值无法识别')
    if not pos(log.get('dpr')):waiting.append('未记录设备像素比')
    start=timestamp(log.get('started'));finish=timestamp(log.get('exported'))
    if not start or not finish:waiting.append('开始或导出时间不完整')
    elif finish<=start:invalid.append('导出时间不晚于开始时间')
    else:out['samplingSeconds']=round(finish-start,2)
    if (log.get('profileAtStart') or {}).get('onlineHint') is True:
        warnings.append('演练开始时浏览器报告在线，需对照断网录像。浏览器值本身不足以判定网络状态。')
    if filled(log.get('userAgent')) and re.search('HeadlessChrome',log['userAgent'],re.I):
        waiting.append('无头浏览器记录不能代替教师真机操作')
    cases=log.get('cases');counts=log.get('counts') or {}
    if not isinstance(cases,list) or any(not isinstance(c,dict) or not isinstance(c.get('id'),str)for c in cases):
        raise ValueError('cases 应为八项课堂记录')
    if sorted(c['id']for c in cases)!=sorted(IDS):invalid.append('现场记录的检查项有漏项、重复或未知编号')
    if not isinstance(counts,dict) or any(not integer(v) for v in counts.values()):raise ValueError('事件计数格式异常')
    for k in ('switchCount','sampleCount','touchCount'):
        if not integer(log.get(k)):invalid.append(k+' 应为非负整数')
    events=log.get('observedScenes') or []
    if not isinstance(events,list):raise ValueError('场景记录格式异常')
    trips=0;seen=set();armed=left=False;prev=-1
    for m in events:
        if not isinstance(m,dict) or not integer(m.get('ms')) or not filled(m.get('id')):
            invalid.append('场景记录缺编号或时间');break
        if m['ms']<prev:invalid.append('场景时间倒退');break
        prev=m['ms'];resource=m['id'];seen.add(resource)
        if resource.startswith('lab/'):
            if armed and left:trips+=1
            armed=True;left=False
        if resource.startswith('demos/') and armed:left=True
    if not EXPECTED<=seen:waiting.append('需复核实际页面或人工记录 '+', '.join(sorted(EXPECTED-seen)))
    if integer(log.get('switchCount')) and trips<log['switchCount']:
        waiting.append('导出场景中可重建的完整往返次数不足，需对照全程录像')
    if log.get('renderWarnings'):waiting.append('有渲染异常记录，需逐项排查')
    if integer(log.get('touchCount')) and log['touchCount']>counts.get('pointerdown',0):
        invalid.append('采样触摸次数超过 pointerdown 次数')
    out['observed']={'reconstructedTrips':trips,'scenes':sorted(seen),'eventCounts':counts}
    out['metrics']={k:log.get(k)for k in ('offlineColdStartMs','screenResponseMs','touchToFrameMs','frameP95Ms','memoryBefore','memoryAfter','sampleCount','touchCount','switchCount')}
    for name,target in [('offlineColdStartMs',5000),('screenResponseMs',100),('frameP95Ms',33.3)]:
        if pos(log.get(name)) and log[name]>target:warnings.append(f'{name} 实录 {log[name]} ms，超过建议值 {target} ms，交由教师按设备与资产规模判断')
    out['cases']=[];material={};failed=[]
    for c in cases:
        key=c['id'];issues=[]
        if c.get('severity')!=IDS.get(key):invalid.append(key+' 严重级别不符')
        for k in ('steps','expected','resource','actual','evidence'):
            if not filled(c.get(k)):issues.append(k+' 缺失或占位')
        if c.get('conclusion') not in ('通过','失败',PENDING):invalid.append(key+' 结论枚举错误')
        if c.get('conclusion')=='失败':failed.append(key)
        elif c.get('conclusion')!='通过':issues.append('教师未标通过')
        if filled(c.get('evidence')):
            names=[name for name in files if name in c['evidence']]
            if not names:issues.append('附件未提供或编号需人工对应')
            for name in names:
                if not files[name].stat().st_size:issues.append('附件为空 '+name)
                if name not in material:material[name]=sha(files[name])
        required={'OFFLINE':['offlineColdStartMs'],'STABILITY':['memoryBefore','memoryAfter'],
            'TOUCH':['touchCount'],'METRICS':['screenResponseMs','frameP95Ms','offlineColdStartMs','sampleCount']}.get(key,[])
        for field in required:
            if not pos(log.get(field)):issues.append(field+' 未取得有效读数')
        if key=='TOUCH':
            for field in ('pointerdown','pointermove','pointerup','pointercancel'):
                if not counts.get(field):issues.append(field+' 缺少事件，需另验系统级触摸')
            if not pos(log.get('touchToFrameMs')):issues.append('缺浏览器事件采样')
        if key=='STABILITY' and (not integer(log.get('switchCount')) or log['switchCount']<20 or trips<20):
            issues.append('不足二十轮完整往返')
        if key=='FULLSCREEN' and counts.get('fullscreenchange',0)<3:issues.append('全屏进入、退出、重进记录不足')
        if issues:waiting.append(key+' 记录不完整')
        out['cases'].append({'id':key,'severity':c.get('severity'),'teacherConclusion':c.get('conclusion'),
               'resource':c.get('resource'),'evidence':c.get('evidence'),'pending':issues})
    out.update(attachmentSha256=material,invalid=invalid,pending=waiting,warnings=warnings,reportedFailures=failed)
    out['conclusion']='失败' if failed or invalid else PENDING if waiting else '现场记录已填，证据待独立复核'
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path)
    p.add_argument('--evidence',type=Path,help='包含教师举证文件的目录，可按文件名索引，不上传。')
    p.add_argument('--stamp',type=Path,default=stamp_path(),help='同一构建的 scene-version.json')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    try:
        report=evaluate(read(a.input),read(a.stamp) if a.stamp else None,a.evidence)
        report['sourceSha256']=sha(a.input)
        if a.output:
            if a.input.resolve()==a.output.resolve():raise ValueError('输出需保留原始记录')
            dump(a.output,report)
        print(json.dumps(report,ensure_ascii=False,indent=1))
        return 1 if report['conclusion']=='失败' else 2 if report['conclusion']==PENDING else 0
    except (ValueError,OSError,TypeError,AttributeError) as err:
        print('无法核对记录',str(err),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
