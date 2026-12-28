"""Cross-check the independent evidence files. Keep individual diagnostics in the evidence directory."""
from pending import *
from candidate_verify import check
from check_focus import inspect_focus
from ui import input_sha
def read(name):return json.loads((RUN/(name+'.json')).read_text())
def validate():
 input_sha()
 c=read('coverage-summary');e=read('extensions');p=read('priority-results');r=read('recovery-summary');pf=read('perspective-fit');s=read('same-points-summary')
 b=read('before-after');d=read('depth-check');ch=read('occlusion')
 h0=(P/'prior'/'inputs.sha256').read_text().splitlines();h=(RUN/'inputs.sha256').read_text().splitlines()
 assert h0[1:]==h[1:] and len(h)==440
 assert h[0].split()[0]==DIGEST==c['digest']==s['current']==b['current_digest']
 assert h0[0].split()[0]==s['previous']==b['old_digest']
 assert c['models']==438 and c['angles']==424 and c['points']==1300 and c['diatomic_ok']==14
 assert c['same_rgba_after_return']==424 and c['frames']==1286 and c['max_distance_error_pm']<=.05001 and c['max_angle_error_deg']<=.05001
 assert len(c['collinear'])==5 and c['angle_overlays']+len(read('all-occluded'))==424
 assert all(v['arcs']==v['expected'] for v in read('all-occluded'))
 assert sum(a['states'] for a in d['summary'].values())==1286
 j=read('joint-depth-summary')
 assert j['keys']==424 and not j['unresolved'] and j['max_err_px']<1
 assert j['ambiguous']==['mol/C2H2'] and j['projection_determinate']==423
 axis=read('axis-depth-summary')
 assert all(axis[q] for q in ['initial','front','side','canvas_unchanged','picked_H4','no_ring_before','trusted']) and not axis['errors']
 assert all(z['success'] for z in e['small']) and len(e['small'])==4
 assert len(e['perspective'])==8 and all(z['ok'] for z in e['perspective'])
 assert len(pf)==8 and all(z['ring_max_px']<.5 and abs(z['source_pm']-z['measured_pm'])<=.05001 and abs(z['source_angle']-z['measured_angles'][0])<=.05001 for z in pf)
 assert p['diatomic']==14 and p['crystals']==4 and p['total_clipboard']==18
 assert all(r['checks'].values()) and read('linear-pair-summary')['valid']
 assert s['keys']==s['correct_values']==438 and not s['issues'] and s['equal_rgba']==dict(initial=438,front=424,side=424,back=424)
 assert s['additional_cases']==438-b['stats']['same_points']
 assert b['stats']['changed_caption']==14
 assert all(x['ok'] and not x['errors'] for x in decoded(RUN/'taps-timing.jsonl.gz'))
 assert all(r['back_equals_initial'] and not r['err'] for r in map(json.loads,(RUN/'trusted.jsonl').read_text().splitlines()[1:]))
 v=check()
 assert not v['screen_inaccessible_without_scroll']
 assert v['pointer_types'].get('touch',0)==v['events']['pointerdown']
 assert all((not a['volume']) or a['volume'][0]*a['volume'][1]>0 for a in ch)
 m=e['motion'];assert m['total']==m['verified'] and m['min_iou']>.97 and m['max_err_px']<.5
 assert m['max_orth_error']<1e-6 and m['max_det_drift']<1e-6
 for f in ['small','touch','mirror','single','pair']:
  assert not any(x['errors'] for x in map(json.loads,(RUN/(f+'.jsonl')).read_text().splitlines()[1:]))
 print('Verified 440 inputs, 438 GLB cases, 424 restored angles, 14 diatomics, 4 crystal sections, paired guidance, perspective, motion and touch.')
if __name__=='__main__':validate()
