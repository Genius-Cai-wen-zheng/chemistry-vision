from bulk_fit import *
def decoded(path):
 with gzip.open(path,'rt') as fp:
  try:
   skip=next(fp)
   for line in fp:yield json.loads(line)
  except EOFError:pass
if __name__=='__main__':
 rows=list(decoded(RUN/'bulk.jsonl.gz'))
 for r in rows:
  if r.get('faults'):
   print(r['key'],r['faults'],r.get('trials',[])[:1],r.get('initial',{}).get('txt','')[:160],r.get('initial',{}).get('events',[])[-3:])
 print(len(rows),collections.Counter(len(r.get('trials',[])) for r in rows))
