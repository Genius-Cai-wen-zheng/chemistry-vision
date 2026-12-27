"""Separate repeated presses of the same control using the recorded next-target timestamp."""
from detail import read,row,link,Path,sys
from export import sha,need,save
def report(root,order='66456'):
 d=root/('live-'+order);q=read(d/'actual.json')
 rows=[];md=['# 讲稿关闭后触屏复查','',
 '在新建 Firefox 断网上下文，以 1366×768 CSS 像素从互动课件独立打开各页。先确认原图中的模型可见，再揭示答案、打开讲稿、关闭讲稿。第 6 页点一次并排测量，第 4 页点一次打开三维测量，第 5 页切换两次孤电子对。课件文件摘要为 '+q['sha256']+'。','',
 '展开窗口须在等待 7.5 秒内显示 iframe，随后另核读所加载的对象编号和视图。每个触点检查中心命中、可信的指针按下与抬起、点击的实际对象、打开后内容和返回状态。第一次点讲稿时按下、抬起命中讲稿，浏览器生成的 click 可能落在已经打开的 dialog。因而同时检查讲稿文字、可信事件和实际按钮。','',
 '按原始事件时间戳分段，直到下一次记录目标之前。原始 targets 数组中的 events 仅列出从该时刻到本轮结束、同名操作累计收到的事件，重复的“返回”和“孤电子对”可能重叠。下表依据根级 checks 每项的原始 events 重新分段，未重复计数。','',
 link('actual.json','原始事件')+' · '+link('windows.json','逐次分段')+' · '+link('../live.py','复跑脚本'),'',
 row('页码与轮次','展开前模型','预期','实际及证据','级别与结论'),row(*['---']*5)]
 for c in q['checks']:
  windows=[];rows.append(dict(id=c['id'],actions=windows));t=c['targets']
  for i,hit in enumerate(t):
   end=t[i+1]['ms']if i<len(t)-1 else float('inf')
   events=[e for e in c['events']if e['trusted'] and hit['ms']<=e['ms']<end]
   down=[v['action']for v in events if v['kind']=='pointerdown'];up=[v['action']for v in events if v['kind']=='pointerup'];clicks=[v['action']or v['id']for v in events if v['kind']=='click']
   ok=hit['hit']and down==up==[hit['act']]and (clicks==[hit['act']]or hit['act']=='notes'and clicks==['dialog'])
   windows.append(dict(act=hit['act'],target=hit['text'],down=down,up=up,click=clicks,hit=hit['hit'],verified=ok))
  result=c.get('passed')and all(x['verified']for x in windows)and c['offline']
  want='显示与隐藏孤电子对'if c['paper']==5 else'打开相同模型，返回原页'
  detail=(c['after']+' → '+c['back'])if c['paper']==5 else(str(c['expanded']['id'])+'，'+str(len(c['expanded']['views']))+' 个视口，回到 '+c['returned']+' '+link(c['openImage'],'展开图'))
  md.append(row(c['id'],c['startModel']['id'],want,detail+' '+link(c['resultImage'],'结果'),'P1 '+('通过'if result else'失败')))
 save(d/'windows.json',dict(script=sha(Path(__file__)),raw=sha(d/'actual.json'),checks=rows))
 md.extend(['','## 逐个按钮','',row('轮次','标签','目标','实际按下与抬起','浏览器 click 目标','级别与结论'),row(*['---']*6)])
 for c in rows:
  for v in c['actions']:
   md.append(row(c['id'],v['target'],v['act'],'、'.join(v['down'])+' → '+'、'.join(v['up']),'、'.join(v['click']),'P1 '+('通过'if v['verified']else'失败')))
 (d/'README.md').write_text('\n'.join(md)+'\n')
 print('实际触点',sum(len(t['actions'])for t in rows),'异常',[(c['id'],v['act'])for c in rows for v in c['actions']if not v['verified']])
if __name__=='__main__':report(Path(sys.argv[1]))
