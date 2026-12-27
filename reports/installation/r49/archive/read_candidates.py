"""Direct, independent local stdio searches. No network, browser, account or LLM."""
from isolated_query import *
import gzip
from contextlib import closing

class Stdio:
    def __init__(self,client):
        self.proc=subprocess.Popen(client.prefix+['mcp'],cwd=client.home,env=client.env,
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        self.seq=0
        h=self.rpc('initialize',dict(protocolVersion='2025-06-18',capabilities={},clientInfo=dict(name='local-retrieval-check',version='1')))
        assert h['serverInfo']['name']=='chemview'
        self.rpc('notifications/initialized',None)
        self.tools={t['name']:t for t in self.rpc('tools/list',{})['tools']}
        assert all(k in self.tools for k in ['search_chemistry','read_chemistry_page'])
    def rpc(self,method,args):
        self.seq+=1
        m=dict(method=method,jsonrpc='2.0')
        if args is not None:m.update(id=self.seq,params=args)
        self.proc.stdin.write(json.dumps(m,ensure_ascii=False).encode()+b'\n')
        self.proc.stdin.flush()
        if args is None:return
        while raw:=self.proc.stdout.readline():
            data=json.loads(raw)
            if self.seq==data.get('id'):
                assert not data.get('error'),data.get('error')
                return data['result']
        raise RuntimeError(self.proc.stderr.read().decode()[:240])
    def call(self,name,**args):
        assert name in self.tools
        r=self.rpc('tools/call',dict(name=name,arguments=args))
        assert not r.get('isError'),(name,r['content'][0]['text'][:240])
        assert len(r['content'])==1 and r['content'][0]['type']=='text'
        return r['content'][0]['text']
    def close(self):
        self.proc.stdin.close()
        assert self.proc.wait(timeout=30)==0

def run(home,tests,out):
    assert __debug__
    c=Local(home)
    cases=[row for row in obj(tests) if row['expected']]
    assert all(r['primary'] and not r['id'].startswith(('N','B','C','P','M','A')) for r in cases)
    out.parent.mkdir(parents=True,exist_ok=True)
    logs=out.with_suffix('.jsonl.gz')
    assert not logs.exists() and not out.exists()
    rows=[]
    with closing(Stdio(c)) as api, gzip.open(logs,'xt',encoding='utf8') as log:
        for r in cases:
            arguments=dict(query=r['question'],excludePersonal=True)
            raw=api.call('search_chemistry',**arguments)
            answer=json.loads(raw)
            assert not answer.get('personal')
            refs=[s['source'] for s in answer['pages']]
            assert len(refs)==len(set(refs))<=8
            print(r['id'],refs,flush=True)
            log.write(json.dumps(dict(id=r['id'],arguments=arguments,toolText=raw),ensure_ascii=False)+'\n')
            rows.append(dict(id=r['id'],pages=refs))
    save(out,dict(**c.metadata,testsSha256=sha(tests.read_bytes()),recordsSha256=sha(logs.read_bytes()),
                  tool='search_chemistry',parameters='Full prompt, default limit, excludePersonal=true',count=len(rows),results=rows))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--home',type=Path,required=True)
    p.add_argument('--tests',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    run(a.home,a.tests,a.out)
