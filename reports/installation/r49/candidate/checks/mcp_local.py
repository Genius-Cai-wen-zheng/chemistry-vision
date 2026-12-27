"""Local-only stdio adapter used for the synthetic upgrade test."""
from isolated import *
from contextlib import contextmanager
import io
from PIL import Image

class Session:
    def __init__(self,profile,entry,cwd):
        self.profile=profile
        self.proc=subprocess.Popen([entry['command'],*entry['args']],env=profile.env,cwd=cwd,
                                   stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        self.serial=0
        hdr=self.rpc('initialize',dict(protocolVersion='2025-06-18',capabilities={},clientInfo={'name':'upgrade-check','version':'1'}))
        assert hdr['serverInfo']['name']=='chemview'
        self.rpc('notifications/initialized',None)
        self.tools=[r['name'] for r in self.rpc('tools/list',{})['tools']]
        assert len(self.tools)==17
    def rpc(self,method,args):
        self.serial+=1
        msg={'jsonrpc':'2.0','method':method}
        if args is not None:msg.update(id=self.serial,params=args)
        self.proc.stdin.write(json.dumps(msg,ensure_ascii=False).encode()+b'\n')
        self.proc.stdin.flush()
        if args is None:return
        while line:=self.proc.stdout.readline():
            reply=json.loads(line)
            if reply.get('id')==self.serial:
                assert 'error' not in reply,reply.get('error')
                return reply['result']
        raise RuntimeError(self.proc.stderr.read().decode()[:280])
    def call(self,tool,**args):
        assert tool in self.tools
        result=self.rpc('tools/call',{'name':tool,'arguments':args})
        records=result['content']
        assert not result.get('isError'),(tool,records[0]['text'][:250])
        if args.get('image'):
            assert records[1]['type']=='image'
            self.last_image=base64.b64decode(records[1]['data'],validate=True)
            with Image.open(io.BytesIO(self.last_image)) as pic:
                self.image_size=pic.size
                pic.verify()
            assert min(self.image_size)>32
        return json.loads(records[0]['text'])
    def close(self):
        self.proc.stdin.close()
        assert self.proc.wait(timeout=25)==0

@contextmanager
def interface(profile,kind='Code',build=None):
    if kind=='Code':
        cwd=profile.home
        entry=read(profile.cfg/'mcp.json')['mcpServers']['chemview']
    else:
        cwd=profile.area/'Kimi-Work'/build
        entry=read(cwd/'kimi.plugin.json')['mcpServers']['chemview']
    service=Session(profile,entry,cwd)
    try:yield service
    finally:service.close()
