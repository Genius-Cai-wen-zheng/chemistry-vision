"""Read-only Chinese case-level reports for R46 comparison, switches, chemistry and held-out ZIP."""
from pathlib import Path
import json,sys
from collections import Counter

def read(f):return json.loads(f.read_bytes())
def clean(s):return ' '.join(str(s).replace('|','﹨').split())
def row(*a):return '|'+'|'.join(clean(s)for s in a)+'|'
def link(path,title='截图'):return f'[{title}]({path})'
def show(a):
 if 'caption'in a and 'images'in a:
  page=a.get('ref',a.get('page'));txt=(a.get('modal')or a['caption']).splitlines()[0]
  if a['images']:return page+'，'+txt+'。图像摘要前 12 位 '+(a.get('imageSHA')or a['sha256'])[:12]
  return a['caption']+'，点击后 '+txt+'，0 张图片。'
 if 'after'in a and 'initial'in a:
  def size(x):return '×'.join(str(round(t,1))for t in (x.get('box')if isinstance(x,dict)else x)[2:4])
  return '原图 '+size(a['initial'])+'，复位后 '+size(a['after'])+' CSS px。'+('变换矩阵相同。'if a.get('baseTransform',a['initial'])==a.get('finalTransform',a['after'])else'变换矩阵不同。')
 if 'body'in a and 'missing'in a:return '缺失词组 '+str(a['missing'])+'，进度 '+str(a['progress'])+'。'
 if 'title'in a and 'header'in a:return a['title']+'，顶栏 '+a['header']
 if 'links'in a:return a['text'][:135]+'。页码 '+ '、'.join(k if isinstance(k,str)else k[0]for k in a['links'])
 if 'paused'in a:return f"暂停 {a['paused']}，保持 {a['later']}，继续后 {a['resumed']}。"
 if 'playDisabled'in a:return a['text']+'。按钮和进度条禁用 '+str(a['playDisabled'] and a['sliderDisabled'])+'，已恢复 '+str(a['enabled'])
 if 'noModal'in a or 'modalClosed'in a:return '弹窗已关闭 '+str(a.get('noModal',a.get('modalClosed')))+'，同一装置 '+str(a['sameMode'])+'，同一文件 '+str(a['sameFile'])+('，进度 '+str(a['progress'])if 'progress'in a else'')
 if 'K'in a:return 'K = '+str(a['K'])+'，计算值 '+', '.join('%.5f%%'%v for v in a['calculatedPercent'])+'。无催化剂 '+a['without']['text']+'。加催化剂 '+a['withCatalyst']['text']
 if 'info'in a:return a['info'][:190]+'。'+a['definition'][:113]
 if 'locationOnly'in a:return '点按前显示“'+a['title']+'”，点按后弹出定位。'
 if 'text'in a and len(a)==1:return a['text'][:142]
 return json.dumps(a,ensure_ascii=False).replace('\\n',' ')[:230]
def build(root):
 old,new=(read(root/lab/'first/actual.json')for lab in ('old','new'))
 source=read(root/'new/export.json')
 ls=['# 单文件实测明细','','[旧版首次操作](old/first/actual.json) · [候选首次操作](new/first/actual.json) · [主流程日志](new/run/operation.json) · [扩展流程日志](new/cross/operation.json) · [原书复算](origins.json)','',
     '同设备模拟、同操作顺序，先测旧文件，再测候选。首次操作均重新打开原始单文件，原图缺失与参考错位按 P2 记录。教学提示偏离当前装置可能误导讲解，因此单独复查当前按钮和内容。','',
     row('文件与资源','操作','预期','原版','候选'),row(*['---']*5)]
 for x,y in zip(old['checks'],new['checks']):
  def short(o,label):
   if 'key'in o:ok=o.get('same')and o['images']==1;v=o['caption'].splitlines()[0]+'，图像 '+str(o['images'])
   else:
    name=source['materials'][o['current']['active']]['name']
    ok=name in o['current']['title']and name in o['caption']
    v=o['current']['title']+'，参考为 '+o['caption'].splitlines()[1]
   return ('P2 通过'if ok else'P2 失败')+'。'+v+' '+link(label+'/first/'+o['beforeShot'],'点按前')+' '+link(label+'/first/'+o['image'],'结果')
  want='显示 '+x['key']+' 原图'if 'key'in x else'标题与参考均为 '+source['materials'][x['current']['active']]['name']
  ls.append(row(x['file']+' '+x['id'],' → '.join(x['steps']),want,short(x,'old'),short(y,'new')))
 ls.extend(['','每个文件在下表按顺序操作。浏览器 tap 模拟触摸，准确设定比例、进度时向对应控件派发 input 事件。日志 steps 数组中的位置、动作和当前资源可按每条 case 的 traceEnd 回查。图像窗口的“复位”通过变换矩阵和实际边框判断。主流程内的参考来源集合与当前文件核对，扩展流程进一步核对标题、主来源顺序及讲解。',''])
 for batch,label in [('run','原有演示和邻项复验'),('cross','补充弹窗、跨专题、返回和相邻科学条件')]:
  q=read(root/'new'/batch/'operation.json');folder='new/'+batch+'/'
  ls.extend(['## '+label,'',str(len(q['cases']))+' 个检查项，'+str(q['counts']['通过'])+' 通过，'+str(q['counts'].get('失败',0))+' 失败。外部请求 '+str(len(q['external']))+'，脚本异常 '+str(len(q['errors']))+'。',''])
  for key,m in q['materials'].items():
   cases=[c for c in q['cases']if c['entry']==key]
   if not cases:continue
   ls.extend(['### '+m['file']+' · '+key,'','SHA-256 为 '+m['sha256']+'。','',
              row('检查项','实时资源','操作','预期','实际','级别与结论'),row(*['---']*6)])
   for c in cases:
    a=c['actual'];proof=link(folder+a['beforeZoom'],'原图')if a.get('beforeZoom')else''
    if c.get('image'):proof+=' '+link(folder+c['image'])
    if c['id'].endswith('-direct-label'):proof+=' '+link(folder+c['id'].replace('-direct-label','-heading')+'.jpg','点按前')
    ls.append(row(c['id'],c['mode'],c['steps'],c['expected'],show(a)+' '+proof,c['severity']+' '+c['conclusion']))
   ls.append('')
 (root/'DETAIL.md').write_text('\n'.join(ls)+'\n',encoding='utf8')
def report_kit(root):
 folder=root/'classroom';r=read(folder/'pages/actual.json');d=read(folder/'delta.json')
 ls=['# 随堂包对应的原页实点','',
 '对应发布根 reports/classroom/ChemistryVision-Classroom.zip。SHA-256 为 '+r['zip']+'。','',
 '[ZIP 与独立服务导出比对](delta.json) · [实际逐按钮记录](pages/actual.json) · [全部教材图与 PDF 校验](images.json) · [服务输入与输出](materials/export.json) · [原有课堂验收范围](e840cf44/DETAIL.md)','',
 '解压出的五个演示文件和七个配套文件直接从本地路径打开。互动课件的十份内嵌数据用播放器的模板及原始字节还原，七份与上述配套文件逐字节相同，另三份以还原件单独检查。下表按不重复资源列出。只评价所列主题打开后的现有按钮，不外推至从任意一个文件进入其他课题。','',
 '每个资源应从教学参考打开所有已有引文。用相同的按钮另查主画面及能打开的说明、全部页数、依据等对话框。逐次比对纸书和 PDF 页、img 解码图与实际发布源图的 SHA-256，关闭后须保留原资源与原文件。定位提示不替代这里应有的图。真实大屏、PowerPoint 放映与 Windows 策略待实机验证。','',
 row('路径或内嵌编号','资源','教学参考图数','原页实际点按数','证据','级别与结论'),row(*['---']*6)]
 for v in r['checks']:
  name=v['file'] if v['kind']=='解压 HTML'else'课件/互动课件.html 内嵌 '+d['inline'][v['id']]['entry']
  ls.append(row(name,v['id'],len(v['groups'].get('教学参考',[])),len(v['calls']),link('pages/'+v['image'],'引用清单') if v.get('image')else'见日志','P2 '+('通过'if v['passed']else'失败')))
 ls.extend(['','## 逐入口复现','',row('资源','入口','控件','预期原页','实际和解码图摘要前 12 位','级别与结论'),row(*['---']*6)])
 for v in r['checks']:
  for q in v['calls']:
   extra=' '+link('pages/'+q['image'])if q.get('image')else''
   ls.append(row(v['id'],q['group'],q['act'],q['key'],q['title'].splitlines()[0]+'，'+q.get('imageSHA','无图')[:12]+'，返回原处 '+str(q['returned'])+extra,'P2 '+('通过'if q['matched'] and q['returned']else'失败')))
 (folder/'PAGES.md').write_text('\n'.join(ls)+'\n',encoding='utf8')
if __name__=='__main__':
 root=Path(sys.argv[1]);build(root)
 if (root/'classroom/pages/actual.json').is_file() and 'finish'in read(root/'classroom/pages/actual.json'):report_kit(root)
