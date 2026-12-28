from pending import *
import csv
def output(name,rows):
 with open(RUN/name,'w',encoding='utf-8-sig',newline='') as fp:
  fields=list(dict.fromkeys(k for r in rows for k in r))
  w=csv.DictWriter(fp,fieldnames=fields);w.writeheader();w.writerows(rows)
def unpack_timing():
 data=[]
 for mode in ['dom','taps']:
  traces=list(decoded(RUN/(mode+'-timing.jsonl.gz')))
  for i,r in enumerate(traces):
   if mode=='taps':
    assert r['ok'] and not r['errors'],r
    shots=[x for x in r['history'] if x['phase']=='capture' and x['event']['name']=='click']
    assert [x['event']['receiver'] for x in shots][1:]==['mv:projection','mv:measure']
    assert all(x['event']['trusted'] and x['event']['targetConnected'] for x in shots)
   for v in r['history']:
    ev=v.get('event') or {}
    data.append({'模型 ID':r['target'],'操作方式':r['mode'],'序列':i+1,'最终启用测量和正交':int(r['ok']),'相对时间 ms':v['dt'],'阶段':v['phase'],'事件':ev.get('name'),'可信':ev.get('trusted'),'接收按钮':ev.get('receiver'),'接收节点编号':ev.get('receiverNode'),'节点仍连接':ev.get('targetConnected'),'当前标题':v['title'],'画布节点':v['canvas'],'投影控制节点':v['projectionButton']['node'],'投影方式':v['projection'],'测量控制节点':v['measure']['node'],'测量状态':v['measure']['cls'],'投影中心命中':v['projectionButton']['hitNode'],'测量中心命中':v['measure']['hitNode']})
 output('准备阶段事件时序.csv',data)
def pull():
 start=list(decoded(RUN/'bulk.jsonl.gz'));resolved={r['key']:r for r in decoded(RUN/'retake.jsonl.gz')};rows=[];extra=[];prompts=[]
 for r in start:
  k=r['key']
  if r['faults']:
   f=resolved[k];assert not f['faults']
   rows.append({'模型 ID':k,'首轮记录':r['faults'][0],'首轮投影':r.get('before',{}).get('proj','未知'),'首轮点序':'-'.join(map(str,r.get('asked',[]))),'首轮实际读数':' '.join(r.get('initial',{}).get('txt','').splitlines()[5:13]) or r.get('exception',''),'稳定复测点序':'-'.join(map(str,f['asked'])),'稳定复测投影':f['before']['proj'],'稳定两点结果':next(q for q in f['two'].splitlines() if 'pm' in q),'稳定三点结果':next((q for q in f['initial']['txt'].splitlines() if '空间角' in q),'双原子，不进入三点模式'),'复测结果':'通过','复测截图':'retake-'+k.split('/')[-1]+'.png'})
  f=resolved.get(k,r)
  if len(f['asked'])==2:prompts.append({'模型 ID':k,'实读':next(q for q in f['two'].splitlines() if 'pm' in q),'测角控件':int(any(f['initial']['buttons']))})
  if len(r['trials'])<2:continue
  events=[v for v in r['initial']['events'] if v[4]=='CANVAS']
  for j,t in enumerate(r['trials'][:-1]):
   if '透视' in t['read']:continue
   m=instance(k);v=r['initial'];n=len(m['X']);sc=estimate(m,v);I,Z=compose(m,np.eye(3),sc,(v['h'],v['w']))
   x,y,w,h=v['box'];read=list(map(int,re.findall(r'#(\d+)',t['read'])))
   for l,i in enumerate(t['asked']):
    if i in read:continue
    e=events[j*3+l];px,py=e[2:4];q,p=round((px-x)*v['w']/w-.5),round((py-y)*v['h']/h-.5)
    node=int(I[p,q]);assert node>=n
    extra.append({'模型 ID':k,'预期序号':i,'实际点击 x':px,'实际点击 y':py,'命中表面':'前方杆段','GLB 杆序':node-n+1,'杆表面超出球前表面':round(float(Z[p,q]/sc-m['X'][i-1,2]-m['r'][i-1]),6),'原始单位':m['extra']['unit'],'换点序列':'-'.join(map(str,r['asked']))})
 output('首轮例外和稳定复测.csv',rows or [{'模型 ID':'—','首轮记录':'本轮没有需要整项稳定复测的例外'}]);output('双原子提示.csv',prompts)
 if extra:output('被前方杆段遮住的点击.csv',extra)
 print(len(rows),len(prompts),len(extra))
if __name__=='__main__':unpack_timing();pull()
