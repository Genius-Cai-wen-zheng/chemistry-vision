from pending import *
def textrows(file):return [json.loads(v) for v in (RUN/(file+'.jsonl')).read_text().splitlines()]
def small():
 states=textrows('small')[1:]
 tests=[]
 for w,h in [(568,320),(667,375)]:
  for name in ['single','pair']:
   prefix=f'{w}-{h}-{name}-';items=[v for v in states if v['tag'].startswith(prefix)]
   a={v['tag'].split(prefix)[1]:v for v in items}
   good=all(d in a for d in ['front','side','back']) and all(len(v['models'])==(1 if name=='single' else 2) for v in items)
   if good:
    good=all(v['controls']['angleLook:'+d][4] for v in items[-4:] for d in ['front','side','back'])
    good &= [o['hash'] for o in items[-4]['models']]==[o['hash'] for o in a['back']['models']]
    good &= all(not v['errors'] and ('109.5°' if name=='single' else '104.5°') in v['txt'] for v in items[-4:])
   tests.append(dict(mode=prefix,success=good,box=items[-1]['models'][-1]['box']))
 return tests
def perspectives():
 tests=[]
 for engine in ['chromium','firefox']:
  rows=textrows('perspective-'+engine);meta=rows[0]
  for r in rows[1:]:
   ok=r.get('same_png',False) and not r.get('err') and all(r[d]['models'][0]['proj']==('orthographic' if d in ['front','side'] else 'perspective') for d in ['initial','front','side','back'])
   if ok:ok=all([int(i) for i in re.findall(r'#(\d+)',r[d]['txt'])][:3]==r['ids'] for d in ['initial','front','side','back'])
   tests.append(dict(engine=engine,protocol=meta['protocol'],version=meta['version'],key=r['key'],ok=ok))
 return tests
def motion():
 fits=json.loads((RUN/'motion-fit.json').read_text());total=0;checked=[];steps=[]
 for row in fits:
  for state in row['states']:
   total+=len(state['checks']);q=[v for v in state['checks'] if 'phase' in v];checked.extend(q);steps.extend(np.diff([v['phase'] for v in q]))
 return dict(total=total,verified=len(checked),min_iou=min(v['iou'] for v in checked),marker_frames=sum(v['marker_max_px'] is not None for v in checked),max_err_px=max(v['marker_max_px'] or 0 for v in checked),max_hull_px=max(v['hull_max_px'] or 0 for v in checked),min_marker_iou=min(v['iou'] for v in checked if v['marker_max_px'] is not None),min_step=min(steps),max_orth_error=max(v['orth_error'] for v in checked),max_det_drift=max(abs(v['det']-1) for v in checked))
if __name__=='__main__':
 a={'small':small(),'perspective':perspectives(),'motion':motion()}
 print(a);(RUN/'extensions.json').write_text(json.dumps(a,ensure_ascii=False,default=float,indent=2))
