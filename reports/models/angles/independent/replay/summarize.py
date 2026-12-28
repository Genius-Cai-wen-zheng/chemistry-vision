from pending import *
from bulk import checks
import csv
def table():
 r0=list(decoded(RUN/'bulk.jsonl.gz'));r1=list(decoded(RUN/'retake.jsonl.gz'));rows=list(decoded(RUN/'all.jsonl.gz'))
 assert len(rows)==438 and set(x['key'] for x in rows)==set(k for k,a in A.items() if a['kind']!='compare')
 fit={v['key']:v for v in [json.loads(line) for line in (RUN/'all-fit.jsonl').read_text().splitlines()]}
 assert len(fit)==438
 quality=[];screens=[];sides=[];segments=[];angles=[];lengths=[];touch=0;noctrl=0;unchanged=0;tally=[];tested=0;near=[]
 digest={Path(l.split('  ',1)[1]).stem:l.split('  ',1)[0] for l in (RUN/'inputs.sha256').read_text().splitlines()}
 for x in rows:
  k=x['key'];m=instance(k);ids=x['asked'];info=fit[k];bad=checks(x,m)
  assert not bad and not x['errors'],(k,bad,x.get('errors'))
  clicks=[e for e in x['initial']['events'] if e[4]=='CANVAS' and e[-1] and e[1]=='mouse']
  assert len(clicks)>=len(ids),(k,clicks)
  tested+=len(ids)
  lpm=float(re.findall(r'([\d.]+)\s*pm',x['two'])[-1]);lengths.append(abs(lpm-x['pm_expected']))
  v={'模型 ID':k,'模型':A[k]['name'],'源 GLB':A[k]['key']+'.glb','源 SHA-256':digest[A[k]['key']],'粒子数':len(m['X']),'点序':'-'.join(map(str,ids)),'距离源 pm':round(x['pm_expected'],7),'距离实读 pm':lpm,'稳定按钮复跑':int('retake' in x)}
  if len(ids)==2:
   noctrl+=not any(x['initial']['buttons'])
   v.update({'测角':'双原子，仅测距'})
  else:
   dvals=[float(re.findall(r'空间角\s*([\d.]+)°',x[d]['txt'])[0]) for d in ['initial','front','side','back']]
   assert np.ptp(dvals)<1e-8
   angles.append(abs(dvals[0]-x['degrees_expected']))
   unchanged+=x['initial']['sha']==x['back']['sha']
   v.update({'测角':x['initial']['buttons'][0][0]+'／'+x['initial']['buttons'][1][0],'空间角源 °':round(x['degrees_expected'],8),'实读 °':dvals[0],'转回 RGBA SHA 相同':int(x['initial']['sha']==x['back']['sha'])})
   if x['initial']['buttons'][0][0]=='横看':near.append(k)
   if 'onscreen_err_deg' in info['front']:
    screens.append((info['front']['onscreen_err_deg'],k,info['front']['onscreen_max_px']))
    v.update({'正视三标记角误差 °':info['front']['onscreen_err_deg']})
   if 'side_x_spread' in info['side']:
    sides.append((info['side']['side_x_spread'],k));v.update({'侧视可见标记横向跨度 px':info['side']['side_x_spread']})
  for d,label in zip(['initial','front','side'],['初始','正视或横看','侧视或沿轴']):
   if d not in info:continue
   q=info[d];quality.append((q['iou'],k,d,q['focus_iou'],abs(q['dscale']),q['frame_absent'],q['frame_pixels']))
   v[label+'完整轮廓 IoU']=round(q['iou'],7);v[label+'排除晶胞框线 IoU']=round(q['focus_iou'],7)
  v['初始 RGBA SHA-256']=x['initial']['sha'];v['转回 RGBA SHA-256']=x.get('back',{}).get('sha','')
  tally.append(v)
 with open(RUN/'全库逐件核对.csv','w',encoding='utf-8-sig',newline='') as out:
  col=list(dict.fromkeys(k for v in tally for k in v));writer=csv.DictWriter(out,fieldnames=col);writer.writeheader();writer.writerows(tally)
 nframes=len(quality)
 results={
 'digest':DIGEST,'models':len(rows),'points':tested,'diatomic_ok':noctrl,'angles':len(angles),'same_rgba_after_return':unchanged,'collinear':near,
 'max_distance_error_pm':max(lengths),'max_angle_error_deg':max(angles),
 'first_pass_fault':[x['key'] for x in r0 if x['faults']],'first_pass_repeated_selection':sum(len(x.get('trials',[]))>1 for x in r0),'first_pass_default_projection':sum('透视' in t['read'] for x in r0 for t in x.get('trials',[])[:-1]),'retake':[x['key'] for x in r1],
 'frames':nframes,'raw_lowest':sorted(quality)[:12],'excluded_frame_lowest':sorted(quality,key=lambda r:r[3])[:12],'raw_iou_percentiles':np.percentile([q[0] for q in quality],[0,5,50,95,100]).tolist(),'focus_iou_percentiles':np.percentile([q[3] for q in quality],[0,5,50,95,100]).tolist(),'max_bbox_scale_error':max(q[4] for q in quality),'angle_overlays':len(screens),'max_overlay_deg_error':max(screens),'max_overlay_px_error':max(screens,key=lambda r:r[-1]),'side_overlays':len(sides),'max_side_spread':max(sides)}
 print(json.dumps(results,ensure_ascii=False,indent=1,default=float))
 (RUN/'coverage-summary.json').write_text(json.dumps(results,ensure_ascii=False,indent=1,default=float))
if __name__=='__main__':table()
