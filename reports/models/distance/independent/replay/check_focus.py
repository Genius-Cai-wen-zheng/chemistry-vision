"""Check teacher-facing hints against independent source geometry and browser state."""
from pending import *
from exceptions import output
import csv
def prompt(x):
 return x['txt'].split('自动旋转')[0].strip().splitlines()[-1]
def angle_buttons(x):
 return [k for k in x['controls'] if k.startswith('angleLook:')]
def pm(d):
 return float(re.search(r'([\d.]+)\s+pm',d)[1])
def inspect_focus():
 old={r['key']:r for r in decoded(P/'prior/reference.jsonl.gz')}
 report={};diff=[];pair=[];crystal=[];clips=[];touch=[]
 for r in decoded(RUN/'diatomic-stages.jsonl.gz'):
  k=r['key'];m=instance(k);assert len(m['N'])==2 and not r['err']
  value=float(np.linalg.norm(m['X'][1]-m['X'][0]))*100
  states=[r[d] for d in ['initial','first','second','third']]
  one,two,three,four=map(prompt,states)
  assert '双原子分子' in one and '两点测距' in one and '再选一点测距' in two and '双原子分子仅测距' in three and four==one,(k,[one,two,three,four])
  assert all('测角' not in v['txt'] and not angle_buttons(v) for v in states)
  assert '再选一点测角' in old[k]['reading'] and abs(value-pm(three))<=.050001 and pm(old[k]['reading'])==pm(three)
  if r['clipboard']:
   assert '只测核间距' in r['clipboard'] and '不安排分子内测角' in r['clipboard'] and '选三点' not in r['clipboard']
   clips.append(dict(界面=k,阶段='两点',所复制的文字=r['clipboard']))
  diff.append({'ID':k,'模型':A[k]['name'],'前版读数与提示':old[k]['reading'],'本版打开测量':one,'本版选一个原子':two,'本版选完两原子':three,'再点第一个原子':four,'GLB 核间距 pm':round(value,7),'测角按钮数':len(angle_buttons(r['second'])),'结论':'距离不变，提示已修正'})
  for v in states:touch.extend(v['events'])
 assert len(diff)==14
 for r in decoded(RUN/'filtered.jsonl.gz'):
  k=r['key'];m=instance(k);nodes=glb(k)['nodes'];cell=m['extra']['cell'];L=cell['lengths'][0]
  interior=[i+1 for i in range(len(m['N'])) if all(abs(a)<.49 for a in nodes[i+1]['translation'])]
  assert sorted(interior)==sorted(s[0] for s in r['samples']) and not r['err']
  seen=[s[0] for s in r['samples'] if s[2]>.76]
  assert seen==r['live']
  assert '双原子' not in r['clipboard'] and '#lab/'+k in r['clipboard']
  for v in [r['full'],r['body'],r['cut'],*r['selections'],r['uncut'],r['all']]:
   assert '双原子' not in v['txt'] and not angle_buttons(v)
   touch.extend(v['events'])
  assert '三点测角' in r['all']['txt'] and r['all']['models'][0]['hash']==r['full']['models'][0]['hash']
  before=prompt(r['body']);after=prompt(r['cut']);picked=prompt(r['selections'][-1]);dist=None
  if k=='solid/NaCl':
   assert seen==[14] and len(interior)==1 and 'Na⁺' in picked
   assert all('选「全部」再测距' in msg for msg in (before,after,picked))
   assert 'pm' not in picked and '再选一点' not in picked
  else:
   assert len(interior)==4 and seen==[6,13] and '三点测角' in before and '两个粒子' in after and '当前仅测距' in picked
   assert '测角' not in picked and '测角' not in after
   dist=float(np.linalg.norm(m['X'][seen[0]-1]-m['X'][seen[1]-1]))*100*L
   assert abs(dist-pm(picked))<=.050001 and abs(dist-L*100/math.sqrt(2))<1e-8
  clips.append(dict(界面=k,阶段='内部且剖切后',所复制的文字=r['clipboard']))
  crystal.append({'ID':k,'晶体':A[k]['name'],'内部（GLB 编号）':'、'.join(map(str,interior)),'内部提示':before,'剖切可见（GLB 编号）':'、'.join(m['N'][i-1] for i in seen),'剖切提示':after,'首点':prompt(r['selections'][0]),'选完可见粒子':picked,'GLB 折算 pm':round(dist,6) if dist else '', '撤销剖切':prompt(r['uncut']),'再选全部':prompt(r['all']),'恢复全图校验':'相同'})
 assert len(crystal)==4
 for r in decoded(RUN/'pair-language.jsonl.gz'):
  keys=[r['left'],r['right']];names=[A['mol/'+i]['name'].split(' · ')[0] for i in keys];count=[len(instance('mol/'+i)['X']) for i in keys]
  init=r['initial'];tip=prompt(init)
  if min(count)==2 and max(count)>2:assert '同一分子至少有三个原子' in tip
  if max(count)==2:assert '双原子' in tip and '测角' not in tip
  clips.append({'界面':' / '.join(keys),'阶段':'进入对比','所复制的文字':r['clipboard']})
  for stage in r['states']:
   j=stage['ix'];seq=stage['steps'];s=stage['clipboard'];assert s==r['clipboard']
   assert '#lab/mol/'+'/'.join(keys) in s
   clips.append({'界面':' / '.join(keys),'阶段':('左' if j==0 else '右')+'侧选点后','所复制的文字':s})
   entire=s.split('出处。')[-1].strip()
   for n,c in zip(names,count):
    if c==2:
     assert n in entire.split('为双原子分子')[0] and '只测核间距' in entire and '不安排分子内测角' in entire
    else:
     assert '讲解' in entire and n in entire.split('讲解')[-1].split('的空间角')[0] and '同一结构中选三点，第二点为顶点' in entire
   if max(count)==2:assert '选三点' not in entire and '正视' not in entire
   if count[j]==2:
    assert '双原子分子仅测距' in prompt(seq[-1]) and not angle_buttons(seq[-1]) and '再选一点测角' not in seq[-1]['txt']
    value=prompt(seq[-1])
   else:
    assert len(angle_buttons(seq[-1]))==3 and '再选一点测角' in prompt(seq[-2])
    value=next(a for a in seq[-1]['txt'].splitlines() if '空间角' in a)
   pair.append({'左侧':keys[0],'右侧':keys[1],'选点侧':'左' if j==0 else '右','进入测量提示':tip,'结果':value,'测角按钮数':len(angle_buttons(seq[-1])),'复制教学说明':entire,'选点前后复制内容':'相同'})
   for v in seq:touch.extend(v['events'])
 assert len(pair)==8
 assert all(x[-1] for x in touch if x[0]=='pointerdown')
 output('双原子前后对照.csv',diff);output('筛选与剖切对照.csv',crystal);output('混合对比与复制核对.csv',pair);output('浏览器复制原文.csv',clips)
 report=dict(diatomic=len(diff),crystals=len(crystal),pair_sides=len(pair),pair_copies=12,total_clipboard=len(clips),trusted_down=sum(x[0]=='pointerdown' for x in touch))
 (RUN/'priority-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=1));print(report)
if __name__=='__main__':inspect_focus()
