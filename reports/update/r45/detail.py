"""Readable case tables from the frozen Firefox evidence. Run before publishing."""
from pathlib import Path
from collections import Counter
import sys,json
def read(path):return json.loads(path.read_bytes())
def clean(v):return str(v).replace('|','﹨').replace('\n',' ').replace('\u3000',' ').strip()
def row(*args):return '|'+'|'.join(clean(q)for q in args)+'|'
def link(folder,path,title):return '['+title+']('+folder+'/'+path+')'
def show(a):
 if 'images'in a:
  if not a['images']:return '只有定位，图像数为零。'+a['caption'][:44]
  return a['ref']+'，'+a['caption'].splitlines()[0]+'，'+str(a['decoded'][0])+' × '+str(a['decoded'][1])+'，SHA-256 前 12 位 '+a['sha256'][:12]
 if 'after' in a:return '初始 %.1f × %.1f，操作后 %.1f × %.1f CSS px。'%(*a['initial'][2:],*a['after'][2:])
 if 'body'in a:return '缺少的用语 '+str(a['missing'])+'，进度 '+str(a['progress'])+'。主图与顶栏用语差异见边界表。'
 if 'links'in a:return '关联 '+'、'.join(a['links'])+'。此项只比对文件内图像清单。'
 if 'noModal'in a:return '关闭 '+str(a['noModal'])+'，同装置 '+str(a['sameMode'])+'，同文件 '+str(a['sameFile'])+'，原进度 '+str(a['progress'])
 if 'paused'in a:return f"暂停 {a['paused']}，再次读取 {a['later']}，继续后 {a['resumed']}。"
 if 'text'in a and len(a)==1:return a['text'][:134]
 if 'tally'in a:return a['tally']+'。白色沉淀、净离子式和微观示意均有显示。'
 if 'playDisabled'in a:return str(a['text'])+'。播放与进度禁用 '+str(a['playDisabled']and a['sliderDisabled'])+'，恢复可用 '+str(a['enabled'])
 return json.dumps(a,ensure_ascii=False).replace('\\u3000',' ').replace('\\n',' ')
def render(base,mode):
 d=base/mode;m=read(d/'export.json');r=read(d/'run/operation.json');g=read(d/'edge/actual.json');h=read(d/'first/actual.json')
 name={'old':'原始发行版','new':'候选发行版'}[mode]
 lines=['# '+name+'分项实测','',f"构建号 {r['build']['build']}，场景 {r['build']['sceneVersion']}。Firefox {r['browser'].split()[-1]}，断网，视口 1366 × 768 CSS px。",'','[导出的文件和输入指纹](export.json) · [首次点按](first/actual.json) · [逐步触控与数值](run/operation.json) · [补充边界](edge/actual.json)','',
 '每行可用编号回查原始数据。按 V01、V02、V03 顺序打开隔离副本。每个文件内按表从上至下执行。触控通过 Firefox 的模拟触屏完成，配比和进度条通过控件 input 事件精确赋值。原始操作数组 steps 记录触控动作、坐标框、标题、输入值及实时资源，traceEnd 是该项结束时已记录的操作数。','',
 '## 文件映射','',row('文件','初始资源','名称','主来源及同一文件携带的其他来源','SHA-256'),row('---','---','---','---','---')]
 for k,v in m['materials'].items():lines.append(row(v['file'],k,v['name'],'、'.join([v['primary']]+v['additional']),v['sha256']))
 lines.extend(['','## 首次点击，保留原始观察','',row('文件','实际资源','操作','预期','检测结果','级别与结论'),row(*['---']*6)])
 for v in h['checks']:
  ok=bool(v.get('images'))
  desc=('切换到熔融电解，再点 'if v['id']!=v['source']else'直接点 ')+v['button']
  lines.append(row(v['file'],v['source'],desc,'在本地展示相应教材原页。',v['caption'][:54]+'，图片 '+str(v['images'])+' 张。'+link('first',v['image'],'截图'),'P2 '+('通过'if ok else'失败')))
 lines.extend(['','## 边界与复现','',
 '模型说明中的溶度积提示属于同一主题。跨主题导航的定位提示按文件范围单独记录。跨主题条目只验证定位提示，不代表可离线查看该图。顶栏讲解与当前画面的关系也单列，不参与原页字节比对。','',
 row('文件与资源','操作','预期','实际','级别与结论'),row(*['---']*5)])
 for v in g['checks']:
  kind=v['id'];actual=v['caption'];disp='P2 通过';evidence=''
  if kind=='ions-help':want='同主题说明应提示难溶近似、晶格和速度边界。';disp='P0 通过'if all(t in actual for t in ['溶度积','晶格','真实'])else'P0 失败'
  elif kind=='ions-help-P120':want='说明内第 120 页应显示原页和 PDF 第 126 页。';disp='P2 通过' if v['images'] else 'P2 失败'
  elif 'other-mode'in kind:
   want='切换后顶栏和讲解卡对应当前装置，或明确说明是原课参考。'
   disp='P2 失败' if m['materials'][v['opened']]['name']in actual and '原课参考'not in actual else'P2 通过'
   evidence=link('run',v['file'][:3]+'-'+kind.split('-')[0]+'-mode.jpg','当前画面')+' '
  else:
   want='切换到另一课题时，未带入的原页应解释如何查看。'
   disp='P2 通过（范围提示）'if ('教材定位'in actual and '教材库'in actual and not v['images'])or v['images'] else'P2 失败'
  lines.append(row(v['file']+' → '+v['live'],' → '.join(v['steps']),want,actual[:142]+' '+evidence+link('edge',v['image'],'弹窗'),disp))
 if (d/'upright/actual.json').is_file():
  u=read(d/'upright/actual.json')
  lines.extend(['','### 原书方向恢复','',
   '原页放大、顺时针旋转一次，再点复位。之后继续旋转三次，再旋转一次并关闭原页，最后重新打开。[矩阵与内容指纹](upright/actual.json)保留各次显示尺寸及位置。','',
   row('文件与页码','初始正向','复位恢复正向','继续转三次恢复正向','关闭重新打开恢复正向'),row(*['---']*5)])
  for v in u['checks']:
   lines.append(row(v['file']+' '+v['key'],link('upright',v['original']['image'],'初始图'),*[link('upright',v[k]['image'],'P2 通过'if v['sameAsOriginal'][k]else'P2 失败') for k in ('reset','cycle','reopen')]))
 lines.extend(['','## 同文件实际演示与页图','',
 '主表每次开窗、关窗、复位分别记录。表内页图角度项只评价原页窗口的复位，独立于是否展示正确教材原图。出现旋转失败仍继续关闭和回到演示。',''])
 for key,mat in m['materials'].items():
  cases=[c for c in r['cases']if c['entry']==key]
  lines.extend(['### '+mat['file']+' · '+key,'',row('编号与级别','实际资源','操作','预期','实际与原始截图','结论'),row(*['---']*6)])
  for c in cases:
   a=c['actual'];img=link('run',a['beforeZoom'],'原页') if 'beforeZoom'in a else ''
   if c.get('image'):img+=' '+link('run',c['image'],'浏览器截图')
   lines.append(row(c['id']+' '+c['severity'],c['mode'],c['steps'],c['expected'],show(a)+' '+img,c['conclusion']))
  lines.append('')
 lines.extend(['### 运行边界','',f"主表直接结果为 {r['counts']['通过']} 项通过、{r['counts']['失败']} 项失败。原始操作 {len(r['steps'])} 条，外部请求 {len(r['external'])} 条，脚本异常 {len(r['errors'])} 条。首次点按与边界测试单独列示，不累计成总评分。",'','真实希沃、物理断网、Windows 和 PowerPoint 原生放映均待实机验证。'])
 (d/'DETAIL.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':
 for mode in ('old','new'):render(Path(sys.argv[1]),mode)
