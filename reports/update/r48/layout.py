"""Present first-viewport evidence and file-matched historical observations separately."""
from pathlib import Path
from detail import read,row,link
from export import sha,need
from association import ROOT_HASH
import sys,shutil,json
def report(root,old):
 a=read(root/'association.json');prior=old/'SHA256SUMS.txt'
 need(sha(prior)==ROOT_HASH==a['previousManifest'],'原验收清单不符')
 sums={s[66:]:s[:64]for s in prior.read_text().splitlines()}
 sec=['# 首屏布局与操作对照','',
  '同一套 Firefox 断网脚本，同型号模拟浏览器和 CSS 视口，同一课件和苯 GLB。各行的操作是进入三维库、点保存与取材、查看网格、打开对应文件，然后先不滚动。检查各控件边界、中心命中、尺寸和横向溢出。模型区及放大、缩小、旋转和复位应直接可用。历史次要控件需滚动和字体换行列作 P2，建议的最小目标为 44 × 44 CSS 像素。','',
  '[输入指纹](identity.json) · [源代码与数据关联](association.json) · [逐动作记录](NATIVE.md)','',
  row('视口和文件','旧版需滚动或首屏命中异常','新版需滚动或首屏命中异常','保存按钮宽度变化','横向超出变化','新版最小控件边长','级别与本轮结论'),row(*['---']*7)]
 zh={'meshReport':'保存核对记录','summary':'SHA 摘要','meshStudy':'打开模型'}
 def names(v):
  words=[]
  for x in v:
   word=zh.get(x,'后续模型项'if x.startswith('meshRow:')else x)
   if word not in words:words.append(word)
  return '、'.join(words)or'无'
 def priorpic(f):
  k=root/'before'/Path(f).parent.name;k.mkdir(exist_ok=True,parents=True);target=k/Path(f).name
  if not target.is_file():shutil.copyfile(old/f,target)
  need(sha(target)==sums[f],'旧图与封存版本不同');return target.relative_to(root).as_posix()
 for size,v in a['layout'].items():
  for file in ['ppt','glb']:
   name='native/ff-'+size+'/'+file+'-fit.jpg';before=priorpic(name);x=v['before'][file];y=v['after'][file]
   z=not y['hidden'] and not y['overflow'] and not y['small'] and y['minButton']>=43.99
   sec.append(row(size+' '+('PPTX'if file=='ppt'else'GLB'),link(before,names(x['hidden'])),link(name,names(y['hidden'])),'%.2f → %.2f'%(x['saveWidth'],y['saveWidth']),str(x['saveOverrun'])+' → '+str(y['saveOverrun']),'%.2f'%y['minButton'],'P2 '+('通过'if z else'失败')))
 sec.extend(['','## 触摸目标与末项','',
 '实际打开第 11 页的四氯化碳。浏览器使用 Chromium 触控输入。必要时只在列表中向上滑动，每次最多 475 个 CSS 像素，末项中心命中后按屏幕坐标实点。上版 4K 需要 '+str(a['priorReach'])+' 次上滑。观察模型名和化学式是否被拆成逐字纵排，以截图和文字的逐行边界为准。脚本中的行数辅助判断，未拿来评估教室后排可读性。','',
 row('视口','实际选择','滑动次数','行数最大值','级别与结论'),row(*['---']*5)])
 for size in a['layout']:
  folder='native/reach-'+size+'/';raw=read(root/folder/'actual.json');z=raw['cases'][1]['actual']
  sec.append(row(link(folder+'actual.json',size),link(folder+'last-item.jpg',z['selected']['id']),z['count'],link(folder+'initial-list.jpg',str(max(t['lines']for t in z['positions'][0]['labels']))),'P1 选择 '+raw['cases'][1]['conclusion']+'，P2 换行 '+raw['cases'][0]['conclusion']))
 sec.extend(['','## 与此前版本字节相同的教学材料','',
 '此处只做内容关联。R47 的证据仍归属于 R47。R48 用独立的发行端重新导出了这些网页，并逐字节比对。两版模板、场景指纹、教学内容和引用图片都必须一致。下方 103 次原页点按为上轮记录，未合并为 R48 的新操作。五个交叉课题的 113、109、24 项原记录同理，校验输入见 [上轮关联摘要](association.json)。','',
 row('主题','上轮原页点按数','对应来源','本轮独立导出 SHA-256'),row(*['---']*4)])
 for k,o in a['previousOpening'].items():
  sec.append(row(k,len(o),'、'.join(sorted(set(c['key']for c in o))),a['sections']['classroom/materials']['htmlSHA256'][k]))
 (root/'LAYOUT.md').write_text('\n'.join(sec)+'\n',encoding='utf8')
if __name__=='__main__':report(Path(sys.argv[1]),Path(sys.argv[2]))
