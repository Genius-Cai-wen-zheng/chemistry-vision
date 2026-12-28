"""Compare model-only RGBA fingerprints and measured values under fixed sample selection."""
from pending import *
import csv
def rows(path):
 with gzip.open(path,'rt',encoding='utf-8') as f:
  x=json.loads(next(f))
  meta=x
  items={r['key']:r for r in (json.loads(line) for line in f)}
 return meta,items
def measure(s):
 m=re.search(r'(\d+(?:\.\d+)?)\s*(pm|°)',s)
 if not m:raise ValueError(s)
 return [float(m[1]),m[2]]
def main():
 pri,old=rows(P/'prior/reference.jsonl.gz');cur,now=rows(RUN/'all.jsonl.gz')
 assert pri['digest']=='180ad28b38668bc8246833e86731f1d673a985e3a33892077d3d30d6d5f89760' and cur['digest']==DIGEST
 assert len(now)==438 and old.keys()==now.keys()
 ref={};changed=[];summary=collections.Counter()
 with open(RUN/'同场景逐项与R50比对.csv','w',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out);w.writerow(['模型 ID','R50 选点','R51 选点','R50 读数行','R51 读数行','相同选择时数值一致','原图 RGBA 一致','正视或横看 RGBA 一致','侧视或沿轴 RGBA 一致','转回 RGBA 一致'])
  for k,r in now.items():
   o=old[k];ids=r['asked'];same=ids==o['ids'];reading=next((s for s in r['initial']['txt'].splitlines() if ('pm' in s or '空间角' in s)),'')
   values=measure(o['reading'])==measure(reading) if same else None
   duties=[]
   summary['items']+=1
   summary['same_points']+=int(same);summary['same_values']+=int(values is True)
   summary['changed_caption']+=int(same and o['reading']!=reading)
   if not same:changed.append(k)
   for name in ['initial','front','side','back']:
    if name not in r or name not in o['states'] or (name in ['front','side'] and not same):
     duties.append(None);continue
    match=o['states'][name]==r[name]['sha'];duties.append(match)
    summary[name+'_compared']+=1;summary[name+'_equal']+=int(match)
    if not match:ref.setdefault(k,[]).append(name)
   w.writerow([k,'-'.join(map(str,o['ids'])),'-'.join(map(str,ids)),o['reading'],reading,values,*duties])
 result={'old_digest':pri['digest'],'current_digest':cur['digest'],'stats':dict(summary),'different_ids':changed,'distinct_rgba':ref}
 print(result)
 (RUN/'before-after.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 return result
if __name__=='__main__':main()
