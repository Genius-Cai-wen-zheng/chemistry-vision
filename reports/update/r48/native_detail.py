"""Render per-action browser evidence without regenerating or altering the raw captures."""
from detail import read,link,row,Path,sys
def pose(a):
 return str(a['pose'])+'，'+a['scale']+'，像素采样 '+str(a['pixelHash'])
def facts(k,a):
 if k=='fileInfo':return '按钮中心命中 '+a['before']['actual']+'，弹出后命中 '+a['after']['actual']
 if k.endswith('-digest'):return '初始全文可辨 '+str(a['before']['readable'])+'，核查后全文可辨 '+str(a['after']['readable'])+'，模型 '+a['after']['active']
 if k.endswith('-collapse'):return '倍率 '+str(a['zoom'])+'，未直接显示的控件 '+str(a['hidden'])
 if k=='teach':return a['current']+'，'+a['text'][:210]
 if k=='packaged-deck':return a['file']+'，'+a['summary']+'。'+a['scope']
 if k=='teaching-caveat':return a['current']+'，'+a['tip']+'，实体与网格采样 '+str([a['solid'],a['grid']])
 if k=='classroom-home':return a['actual']+'，'+a['visual']
 if k=='tap-reset':return '复位后 '+pose(a['after'])+'。读取顺序 '+' → '.join(e['event']+' '+e['scale']for e in a['events'])
 if 'id'in a and 'pose'in a:return a['id']+'，'+pose(a)+('，'+a['title']if 'ref'in a else'')
 if k.endswith('-size'):return '低于建议尺寸 '+str(a['small'])+'，横向超出 '+str(a['overflow'])
 if k.endswith('-fit'):
  return '三维区宽高 %.1f × %.1f，弹窗水平溢出 %.1f，首屏未直接显示的控件 '%tuple(a['stage'][2:]+[a['scrollW']])+str(a['hidden'])
 if k.endswith('-turn'):return '，'.join(l+str(a[q]['pose'])for l,q in [('左','left'),('右','right'),('上','up'),('下','down')])
 if k.endswith('-zoom'):return a['near']['scale']+' → '+a['far']['scale']
 if k.endswith('-mode'):return '实体与网格采样标识 '+str(a['solid']['pixelHash'])+'、'+str(a['grid']['pixelHash'])
 if k.endswith('-reset'):return '初始 '+pose(a['initial'])+'。复位 '+pose(a['after'])
 if k.endswith('-report'):return str(a['matching'])+' 项一致，'+str(a['ids'])
 if k.endswith('-drag'):return '拖过后 '+pose(a['after'])+'，松手等待后相同 '+str(a['after']==a['still'])
 if k.endswith('-retouch'):return '再按 '+str(a['first']['pose'])+'，再拖 '+str(a['second']['pose'])
 if k.endswith('-pinch'):return a['pinched']['scale']+'，转为单指后移动 3 CSS 像素，转动 %.3f°，抬手 '%a['angleAt3px']+a['after']['scale']
 if k.endswith('-cancel')or k.endswith('-leave'):return '、'.join(x[0]for x in a['events'])+'。末状态 '+pose(a.get('done',a.get('released')))
 if k.endswith('-finger-scroll'):return '按钮纵坐标从 %.2f 到 %.2f，中心命中 '%(a['before']['y'],a['after']['y'])+str(a['hit'])
 if k.endswith('-scroll')and 'report'in a:return '单指上滑后，保存记录、打开模型、摘要依次可达 '+str([a['report'],a['model'],a['summary']])
 if k=='initial-list':return '七项行高 '+str([round(o['h'],1)for o in a['labels']])+'，可滚动距离 '+str(a['more'])
 if k=='last-item':return '手指上滑 '+str(a['count'])+' 次，末项为 '+str(a['selected'].get('id'))
 if k=='retry':return a['note']+'，'+a['canvas']['id']
 if k=='ppt-file':return a['note']
 return str(a)[:175]
def build(root):
 files=sorted((root/'native').glob('*/actual.json'));main=read(files[0])
 s=['# 三维文件核对页的独立操作记录','',
 '网页直接打开“保存与取材”后点“查看网格”，再用“打开 PPTX 或 GLB”选择原文件。页面使用浏览器文件选择器，测试过程没有替换业务函数。浏览器下载的核对记录与 PowerPoint 文件实际关系表、GLB 字节、网页原件索引逐一比对。','',
 'Firefox 在离线浏览器中打开本地文件。Chromium 按本机管理策略限制 file 访问，用本机回环地址载入同一份网页，外部请求按规则拒绝。前者用真实浏览器 tap 和文件选择事件，后者另外使用浏览器级触控事件。表格中的像素采样为画布可见状态变化的辅证，不能单独证明几何正确。','',
 '## 输入原件','',row('文件','SHA-256'),row('---','---')]
 for n,h in main['sources'].items():s.append(row(n,h))
 s.extend(['','## 课件中的对象','',row('页码','关系','对象','匹配编号','SHA-256'),row(*['---']*5)])
 for v in main['expected']['rows']:s.append(row(v['number'],v['relation'],v['object'],v['id'],v['sha256']))
 s.extend(['','独立 GLB 为 '+main['expected']['glb']['id']+'。核对页的布局检查分两层，先确认画布和常用按钮可点，再检查文字是否超宽、按钮是否达到建议尺寸。首屏可以滚动的项目另列在 fit 行和总报告中；列表的换行问题还需结合截图判断。截图中的视口尺寸是 CSS 像素。',''])
 for file in files:
  q=read(file);prefix=file.parent.relative_to(root).as_posix()+'/'
  s.extend(['## '+file.parent.name,'',q['browser']+'，'+str(q['viewport'])+'，'+q['method']+'。'+link(prefix+'actual.json','原始记录')+'。'+str(len(q['cases']))+' 项，'+str(q['counts'].get('通过',0))+' 通过，'+str(q['counts'].get('失败',0))+' 失败。','',
   row('编号','复现操作','预期','实际结果','级别与结论'),row(*['---']*5)])
  for c in q['cases']:
   k=c['id'];a=c['actual'];proof=' '+link(prefix+c['image']) if c.get('image')else''
   if k.endswith('-report'):proof+=' '+link(prefix+a['file'],'下载记录')
   s.append(row(k,c['steps'],c['expected'],facts(k,a)+proof,c['severity']+' '+c['conclusion']))
  s.append('')
 (root/'NATIVE.md').write_text('\n'.join(s)+'\n')
def ethyl(root):
 s=['# 关闭教学参考后的侧栏点按复查','',
 '从随堂包首页进入第 06 项溴乙烷的消去，按顺序点击步骤编号 0、1、2。分别从教学参考中打开六张图并关闭，随后回到侧栏，逐次点开 117、52、56 页。全部使用 Firefox 断网 file 模式和 1366 × 768 视口。期望窗口打开，图像解码后与对应教材页的发布字节相符，关闭后仍停在步骤 2。','',
 '两轮对照只改变主动点按间隔。快点轮仍包含浏览器自动等候目标可点、图像解码、关闭弹窗和取证的时间，不能由此断言高负载下必然没有漏点。7.5 秒为开窗观察上限，不是性能分数。','']
 for trial in ('teacher','fast'):
  path='ethyl/'+trial+'/';q=read(root/path/'actual.json')
  s.extend(['## 额外点按间隔 '+str(q['waitBetweenActionsMs'])+' 毫秒','',
   q['file']+'，SHA-256 为 '+q['sha256']+'。'+link(path+'actual.json','原始事件')+' · '+link(path+q['image'],'阶段 2')+'。','',
   row('入口','源页','预期操作','实际接收的点击','显示与关闭后步骤','级别与结论'),row(*['---']*6)])
  for v in q['checks']:
   clicks=[e['button']for e in v['events'] if e['event']=='click']
   caption=v.get('caption','未开窗').splitlines()[0]+'，仍为步骤 2 '+v['stepStill2']
   if 'image'in v:caption+=' '+link(path+v['image'])
   s.append(row('侧栏'if v['route'].startswith('side')else'教学参考',v['source'],v['action'],'、'.join(clicks),caption,'P1 '+('通过'if v['pass'] and v['stepStill2']=='true' else'失败')))
  s.append('')
 (root/'ETHYL.md').write_text('\n'.join(s)+'\n')
if __name__=='__main__':
 root=Path(sys.argv[1]);build(root)
 if (root/'ethyl').is_dir():ethyl(root)
