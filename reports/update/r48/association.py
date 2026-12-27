"""Carry previous observations only when the HTML bytes, page sources and scene data still match."""
from pathlib import Path
from export import read,sha,save,need,now
from zipfile import ZipFile
import sys,hashlib
ROOT_HASH='cc0dbebc70d36c1d5ba13eb68bb0638b63f4dcdc6a052a67e8e25cd063f347d7'
def build(out,prior):
 manifest=prior/'SHA256SUMS.txt';need(sha(manifest)==ROOT_HASH,'上一轮原始清单变化')
 refs={s[66:]:s[:64]for s in manifest.read_text().splitlines()}
 r=dict(start=now(),script=sha(Path(__file__)),previousManifest=ROOT_HASH,documents={},sections={},layout={},scope='同一文件的前轮证据，未计作本轮新操作')
 def older(name):
  f=prior/name;h=sha(f);need(h==refs[name],'前轮归档内容变化 '+name);r['documents'][name]=h;return read(f)
 for section in ['new','classroom/materials']:
  ss=section+'/export.json';a=older(ss);b=read(out/ss)
  left,right=[{k:v['sha256']for k,v in md['materials'].items()} for md in (a,b)]
  need(left==right and a['sources']==b['sources'],'前后两轮主题内容不等，不能沿用证据 '+section)
  need(a['stamp']['sceneVersion']==b['stamp']['sceneVersion']and a['files']['dist/data/stage.html']==b['files']['dist/data/stage.html'],'场景或模板有改动')
  for k,m in b['materials'].items():
   need(sha(out/section/'fixtures'/m['file'])==right[k],'导出字节变化 '+k)
  r['sections'][section]=dict(htmlSHA256=right,sourcePages=len(b['sources']),oldBuild=a['stamp'],build=b['stamp'],sameStage=a['files']['dist/data/stage.html'])
 pages=older('classroom/pages/actual.json');q=read(out/'classroom/materials/export.json')
 r['previousOpening']={}
 for v in pages['checks']:
  k=v['id'];need(v['passed'] and q['materials'][k]['sha256']==v['sha256'],'操作文件不同 '+k)
  rows=[]
  for x in v['calls']:
   h=q['materials'][k]['images'][x['key']];need(x['matched']and x['returned']and x['imageSHA']==h,'原页不对应 '+x['key'])
   rows.append(dict(group=x['group'],key=x['key'],act=x['act'],sha256=h,matched=x['matched'],returned=x['returned']))
  r['previousOpening'][k]=rows
 r['previousCrossTests']={}
 for name in ['new/run/operation.json','new/cross/operation.json','new/markers/actual.json']:
  doc=older(name);n=len(doc.get('checks',doc.get('cases',[])))
  ok=all(c.get('pass',c.get('conclusion')=='通过')for c in doc.get('checks',doc.get('cases',[])))
  need(ok,'前版有失败，不自动认定新版本通过')
  r['previousCrossTests'][name]=n
 for size in ['1024x600','1366x768','1920x1080','3840x2160']:
  k='native/ff-'+size+'/actual.json'
  def layout(doc):
   a={}
   for c in doc['cases']:
    if not c['id'].endswith('-fit'):continue
    x=c['actual'];rects=x['buttons'];b=next(z for z in rects if z['key']=='meshReport')
    a[c['id'][:3]]=dict(hidden=x['hidden'],overflow=x['overflow'],small=x['small'],minButton=min(min(t['box'][2:])for t in rects),maxOverflow=max(t['overrun']for t in rects),saveWidth=b['box'][2],saveOverrun=b['overrun'],stageSize=x['stage'][2:],firstRowHeight=next((z['box'][3]for z in rects if z['key']=='meshRow:0'),None))
   return a
  a,b=older(k),read(out/k)
  need(a['script']==b['script']==sha(out/'mesh_gui.py'),'前后不是同一操作脚本')
  need(a['viewport']==b['viewport'] and a['expected']==b['expected']and a['browser']==b['browser'],'环境或模型不一致')
  r['layout'][size]=dict(before=layout(a),after=layout(b))
 r['priorReach']=older('native/reach-3840x2160/actual.json')['cases'][-1]['actual']['count']
 r['currentReach']=read(out/'native/reach-3840x2160/actual.json')['cases'][-1]['actual']['count']
 r['finish']=now();save(out/'association.json',r)
 print('同一 HTML 文件的上轮原页点按证据数',sum(len(v)for v in r['previousOpening'].values()))
 print('本轮前后布局对比',[(k,v['before']['ppt']['saveOverrun'],v['after']['ppt']['saveOverrun'])for k,v in r['layout'].items()])
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
