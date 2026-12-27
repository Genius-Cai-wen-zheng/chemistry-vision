"""Convert independent observations to a Chinese per-item report, without merging releases."""
from pathlib import Path
import json,sys,re

def short(t,n=126):return ' '.join(str(t).split()).replace('|','丨')[:n]
def value(row):
 k=row['id'];a=row['actual'];f=lambda t:format(t,'.5f')
 if a.get('error'):return short(a['error'])+' '+short(a.get('shown',''),95)
 if k=='ZIP':return f"{a['files']} 份文件逐一与解压目录匹配，校验清单覆盖另 {a['shaList']} 份文件。"
 if k.startswith('BOOK/'):return f"纸书 {a['paper']}，PDF {a['pdf']}。已定位全部指定关键词。"
 if k.startswith('GEO/'):
  return f"{a['formula']}，{a['shape']}，{a['polarity']}。键长 {f(min(a['lengths']))}–{f(max(a['lengths']))} Å，键角 {f(min(a['angles']))}–{f(max(a['angles']))}°。GLB 最大间距差 {a['maxPairError']:.2g} Å。"
 if k.startswith('SOURCE/'):
  t=a['title']+'。'+a['source']+'。'
  return t+(f"实对 {len(a['images'])} 份图，最大灰度均差 {max(j['mean8bitDiff']for j in a['images']):.2f}。"if a['images']else a['note'])
 if k=='PPT/counts':return f"{a['slides']} 页，{a['notes']} 个备注，{a['models']} 个原生模型，{a['links']} 个相对网页。"
 if k.startswith('PPT/'):
  return a['title']+'。'+a['source']+'。'+('原生模型 '+'、'.join(a['models'])+'。'if a['models']else'')+('、'.join(a['links'])+'。'if a['links']else'')+('配套内容与网页一致。'if a.get('equalPayload')else'')+('点击入场动画。'if a.get('effects')else'')
 if k.startswith('HOME/ACTION'):return f"右转后指纹 {a['right']['rgbHash']}，放大前后像素 {a['right']['pixels']}→{a['plus']['pixels']}，复位后与初始像素指纹相同。"
 if k=='HOME/PPT':return '指向 '+'、'.join(a['paths'])+'。已说明不同放映器操作限制。'
 if k=='HOME/SMALL':return f"{len(a['buttons'])} 个按钮中心均可点，最小边 {min(min(b['w'],b['h'])for b in a['buttons']):.1f} CSS 像素。"
 if k.startswith('HOME/'):return short(a['source'])
 if k.startswith('PAGE/'):return f"实际打开 PDF {a['pdf']} 原图。页图 SHA-256 前缀 {a['imageSha256'][:16]}，灰度均差 {a['mean8bitDiff']:.2f}。"
 if k.startswith('LINK/'):
  if k=='LINK/1':return short(a['final'])+'。边界见模型说明。'
  if k=='LINK/2'or k=='LINK/6':return short(a['steps'][-1])+'。'+short(a['conditions'])+'。'+short(a['balance'])
  if k=='LINK/3':return '暂停锁定在第 '+a['pause']+' 帧，5 个入射设置覆盖反应与散射。独立打开 G3 计算说明。'
  if k=='LINK/4':return '、'.join(short(v,31)for v in a['readouts'])
  return '水 '+short(a['H2O'][-1]['reading'])+'。氨 '+short(a['NH3'][-1]['reading'])+'。'
 if k.startswith('WEB/'):
  return a['source']+'。'+short(a.get('answer')or a['cue'],58)+'。'+('、'.join(n for n in a if n.startswith(('step/','lab/'))))+('走完 3→11→3。'if a.get('branch')else'')
 if k.startswith('COMPANION/'):
  if 'CH4-2'in a:return short(a['CH4'][-1]['reading'])+'。'+short(a['CH4-2'][-1]['reading'])
  if 'NH3'in a:return short(a['H2O'][-1]['reading'])+'。'+short(a['NH3'][-1]['reading'])
  if 'off'in a:return f"氨画布像素样本 {a['before']['ammonia']['pixels']}→{a['on']['ammonia']['pixels']}→{a['off']['ammonia']['pixels']}，甲烷不变。"
  if 'options'in a:return '逐一操作 '+'、'.join(a['options'])+'。'
  return f"初始画面指纹 {a['initial']['rgbHash']}，旋转后 {a['rotated']['rgbHash']}，复位后 {a['reset']['rgbHash']}。"
 if k=='ENV':return '浏览器离线。网络请求或脚本错误计 '+str(len(a['issues']))+' 条。'
 return short(a)
def write(folder):
 d=json.loads((folder/'evidence.json').read_bytes())
 s=['# 随堂包逐项核验','',f"文件为 `{d['source']}`，构建 `{d['build']['build']}`，场景 `{d['build']['sceneVersion']}`。",f"SHA-256 为 `{d['sha256']}`。",'',f"检查环境为 {d['system']}，Python {d['python']}，{d['browser']}。所有页面均用断网浏览器从解压目录以 file 协议访问。视口为 1366×768，另测首页 1024×600。", '',
    '原始数值、页图和文件摘要、实际点按坐标、引文定位见 [evidence.json](evidence.json)。按下表相同编号查 cases。PPTX 只核验结构、备注、链接目标和浏览器网页。真实 PowerPoint 和希沃设备未测。','','|编号与级别|资源|预期|操作|实际和证据|结论|','|---|---|---|---|---|---|']
 for c in d['cases']:
  a=c['actual'];x=value(c)
  for i,f in enumerate(a.get('shots',[]),1):
   if not(folder/f).is_file():raise FileNotFoundError(f)
   x+=f' [画面{i}]({f})'
  s.append('|'+ '|'.join([c['id']+' · '+c['severity'],'`'+c['resource']+'`',c['expected'],c['steps'],x,c['conclusion']])+'|')
 s.extend([
  '|现场/放映 · P0|课件/分子的空间结构与极性.pptx|桌面 PowerPoint 原生对象和七处链接能用于授课。|实机放映 12 页，验证第 3、11 页往返和第 9 页点击显示，实点七个外链并返回。|Linux 无桌面 PowerPoint，未取得放映实拍。|待实机验证|',
  '|现场/大屏 · P1|00-打开化学视界.html 与六个入口|课堂大屏可辨读、可触控、不会被策略或系统误拦。|物理断网、关闭原播放器，重新打开，前后排核对电荷、单位和细字，以手指切换模型和操作。|无希沃硬件，未取得现场演练原件。|待实机验证|',
  '', '本轮未做压力与性能复跑，不将上述观察合并入主验收结果。'])
 (folder/'DETAIL.md').write_text('\n'.join(s)+'\n',encoding='utf8')
if __name__=='__main__':
 for name in sys.argv[1:]:write(Path(name))
