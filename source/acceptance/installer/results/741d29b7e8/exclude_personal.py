"""Verify opt-out with a synthetic record and Linux inotify, never a teacher account."""
import ctypes, io, json, os, platform, struct, subprocess
from contextlib import contextmanager
from PIL import Image
from release_check import options,isolated,save,digest

def fixture(root):
    directory=root/'个人资料'
    directory.mkdir()
    key='CV-31313131313131313131'
    marker='CV_SYNTHETIC_43'
    buf=io.BytesIO()
    Image.new('RGB',(32,32),(170,210,200)).save(buf,'JPEG')
    image=buf.getvalue()
    content=dict(group='本地测试',title='分子极性 '+marker,lessons=['422'],tags=['分子极性','空间结构'],summary='独立验收合成样本')
    version=dict(format='chemistry-vision.material/v1',id=key,family=key,depth=1,source='B4-P57',
        input={'content':content},previewDigests=[digest(image)])
    doc=json.dumps(version,ensure_ascii=False).encode()
    review=dict(format='chemistry-vision.review/v1',id=key,family=key,digest=digest(doc),use=True,note='仅测隔离样本')
    (directory/(key+'-preview-00.jpg')).write_bytes(image)
    (directory/(key+'.json')).write_bytes(doc)
    (directory/'review-1000000000000000000-11111111111111111111.json').write_text(json.dumps(review),encoding='utf8')
    return directory,key,marker

@contextmanager
def observe(directory):
    # IN_OPEN and IN_ACCESS include file opens/reads and directory enumeration.
    if platform.system()!='Linux':
        raise RuntimeError('Linux inotify required')
    libc=ctypes.CDLL(None,use_errno=True)
    events=0x20|0x01
    fd=libc.inotify_init1(os.O_CLOEXEC|os.O_NONBLOCK)
    if fd<0:
        raise OSError(ctypes.get_errno(),'Cannot start inotify')
    try:
        wd=libc.inotify_add_watch(fd,os.fsencode(directory),events)
        if wd<0:
            raise OSError(ctypes.get_errno(),'Cannot watch synthetic data')
        def collect():
            found=set()
            while True:
                try:
                    buf=os.read(fd,65536)
                except BlockingIOError:
                    return found
                offset=0
                while offset<len(buf):
                    watch,mask,cookie,size=struct.unpack_from('iIII',buf,offset)
                    assert watch==wd and not (mask&0x4000), 'inotify queue overflow'
                    offset+=16
                    name=buf[offset:offset+size].split(b'\0',1)[0].decode()
                    offset+=size
                    if mask&events:
                        found.add(name or '.')
        yield collect
    finally:
        os.close(fd)

@contextmanager
def server(root,prefix,env):
    p=subprocess.Popen(prefix+['mcp'],env=env,cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    i=0
    def rpc(method,args,notify=False):
        nonlocal i
        i+=1
        msg={'jsonrpc':'2.0','method':method,'params':args}
        if not notify:
            msg['id']=i
        p.stdin.write(json.dumps(msg,ensure_ascii=False).encode()+b'\n')
        p.stdin.flush()
        if notify:
            return
        while line:=p.stdout.readline():
            value=json.loads(line)
            if value.get('id')==i:
                assert 'error' not in value, method
                return value['result']
        raise RuntimeError('Unexpected stdio close')
    try:
        hdr=rpc('initialize',{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'synthetic-privacy','version':'1'}})
        assert hdr['serverInfo']['name']=='chemview'
        rpc('notifications/initialized',{},True)
        tools={t['name']:t['inputSchema'].get('properties',{}) for t in rpc('tools/list',{})['tools']}
        def run(tool,args):
            assert tools[tool]['excludePersonal']['type']=='boolean'
            result=rpc('tools/call',dict(name=tool,arguments=args))
            assert not result.get('isError'),tool
            return json.loads(result['content'][0]['text'])
        yield run
    finally:
        p.stdin.close()
        try:
            assert p.wait(timeout=15)==0
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            raise

def main():
    repo,out,spec=options()
    probes={'search_chemistry':{'query':'分子极性','lesson':'422'},'prepare_lesson':{'segments':['分子极性','空间结构']},'get_lesson':{'id':'422'}}
    results=[]
    with isolated(repo,out,spec) as (root,prefix,env):
        directory,key,marker=fixture(root)
        snapshot=lambda: {f.name:digest(f.read_bytes()) for f in directory.iterdir()}
        original=snapshot()
        for tool,inputs in probes.items():
            # First call is always excluded. Default/false controls prove the fixture is discoverable.
            with observe(directory) as collect, server(root,prefix,env) as call:
                assert not collect(), 'Unexpected startup access'
                for phase,flag in [('cold',True),('default',None),('warm',True),('explicitFalse',False),('afterFalse',True)]:
                    params=inputs if flag is None else {**inputs,'excludePersonal':flag}
                    value=call(tool,params)
                    files=collect()
                    sections=value['segments'] if tool=='prepare_lesson' else [value]
                    nonempty=all(row['lesson']['id']=='422' if tool=='get_lesson' else bool(row['pages']) for row in sections)
                    personal=[row['personal'] for row in sections]
                    returned=all(any(item['id']==key and marker in item['title'] for item in (items or [])) for items in personal)
                    visible=marker in json.dumps(value,ensure_ascii=False)
                    clean=all(items==[] for items in personal) and not visible and not files
                    positive=returned and visible and key+'.json' in files and '.' in files
                    ok=nonempty and (clean if flag else positive)
                    results.append(dict(tool=tool,phase=phase,excludePersonal=flag,textbookResult=nonempty,syntheticRecord=visible,
                        privateDirectoryOrFilesAccessed=bool(files),distinctPrivateFiles=len(files-{'.'}),ok=ok))
        unchanged=original==snapshot()
    save(out,dict(method='Linux inotify IN_OPEN + IN_ACCESS, temporary synthetic selected version, fresh server per tool',
        cases=len(results),excluded=sum(r['excludePersonal'] is True for r in results),controls=sum(r['excludePersonal'] is not True for r in results),
        recordsUnchanged=unchanged,ok=unchanged and all(r['ok'] for r in results),probes=results))
if __name__=='__main__':
    main()
