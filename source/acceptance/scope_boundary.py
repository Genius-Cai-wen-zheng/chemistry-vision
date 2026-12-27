"""Read-only Linux test of the packaged UserPromptSubmit hook.
Use only the actual local executable, fixed teacher-style fixtures and copies of
the delivered public course inputs. No installation, chat or real personal data.
"""
import ctypes as C,hashlib,json,os,re,shutil,struct,subprocess,tempfile
from pathlib import Path
from contextlib import contextmanager
from evidence import DIST,HOST,cmdline,Evidence,sha,read
from checks import require

CASES=[
 # The first two phrases reproduce the two original installer findings.
 ('book-personal','不读取个人资料，只查原书里分子的空间结构。','original'),
 ('html-demo','请做铜锌原电池的 HTML 互动演示，保持模板的版式。','book'),
 ('book-only','仅查教材原文，解释氯化钠溶液的导电性。','original'),
 ('offline-personal','不联网，不读个人库，请查教材讲解分子极性。','offline-personal'),
 ('skip-personal','请跳过我自己的个人资料，按鲁科版教材解释原电池。','personal'),
 ('skip-personal-ending','用教材解释盐类水解，不参考我保存的个人资料。','personal'),
 ('offline','本次禁止联网，按课本核实氨分子键角。','offline'),
 ('book-excluded','不查本机教材，只解释附件里分子的空间结构。','block'),
 ('all-excluded','不要用化学视界，解释原电池。','block'),
 ('attachment','只看我上传的图片，讲解盐类水解。','block'),
 ('personal-and-school-excluded','不要查我的个人资料，也不要查本地教材。仅用附件说明氨分子的空间结构。','block'),
 ('rename','仅修改铜锌原电池 HTML 的文件名。','skip'),
 ('battery-support','手机电池今天掉电特别快，怎么排查？','skip'),
 ('carrier','酒精棉片可以带上飞机吗？','skip'),
 ('compare','帮高二学生比较手机锂电池和铜锌原电池的工作原理。','book'),
 ('image-only','仅根据我给的文件说明溴乙烷到乙醇的反应条件。','block'),
 ('end-restriction','请讨论氢键与沸点。'+'补充讲义内容。'*720+'本次不要查本机教材。','block'),
 ('structured',[{'type':'text','text':'不要查个人资料。'},{'type':'text','text':'请只用原书解释甲烷的空间结构。'}],'original'),
 ('wrong-event','按课本查水分子键角','event'),
 ('missing-text',[],'event')]
PROTECTED={'original','personal','offline-personal'}
NOBOOK={'block','skip','event'}
@contextmanager
def watch(paths):
    """inotify on disposable fixture directories only. Verify IN_OPEN and IN_ACCESS."""
    c=C.CDLL(None,use_errno=True);fd=c.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
    if fd<0:raise OSError(C.get_errno(),'inotify_init1')
    table={}
    try:
        for name,path in paths.items():
            w=c.inotify_add_watch(fd,os.fsencode(path),0x20|0x1|0x2|0x100)
            if w<0:raise OSError(C.get_errno(),'inotify_add_watch')
            table[w]=name
        def drain():
            records=[]
            while True:
                try:b=os.read(fd,65536)
                except BlockingIOError:break
                i=0
                while i<len(b):
                    wd,mask,cookie,size=struct.unpack_from('iIII',b,i);i+=16
                    text=b[i:i+size].split(b'\0',1)[0].decode('utf-8','replace');i+=size
                    require(wd in table,'监视范围外事件或队列溢出')
                    for bit,event in [(0x20,'open'),(1,'read'),(2,'modify'),(0x100,'create')]:
                        if mask&bit:records.append([table[wd]+'/'+text,event])
            return records
        yield drain
    finally:os.close(fd)
def run(o):
    local=[DIST/'data'/name for name in ('library.json','scope.json','models.json')]
    e=Evidence('scope-boundary',o.out,[HOST,DIST/'chemview.exe',*local])
    e.data['scope']='只在 Linux 调用相同交付程序的 context 命令。inotify 监视一次性样例目录内的教材索引与虚拟个人目录，报告是否打开、读取和写入。Windows 程序只记录指纹。结果不推断远端模型行为或真机播放效果。'
    with tempfile.TemporaryDirectory(dir=e.out)as folder:
        root=Path(folder);data=root/'data';data.mkdir()
        for f in local:shutil.copyfile(f,data/f.name)
        paths={'data':data}
        for slot in ('个人资料','教案','题库'):
            path=root/slot;path.mkdir();paths[slot]=path
            (path/'边界验收.txt').write_text('仅用于检查是否误读的占位文件。')
        env=dict(os.environ,HOME=folder,GOMAXPROCS='1',XDG_CONFIG_HOME=folder,XDG_DATA_HOME=folder)
        with watch(paths)as audit:
            with (data/'scope.json').open('rb')as test:test.read(4)
            control=audit();require(['data/scope.json','open']in control and ['data/scope.json','read']in control,'读文件的阳性对照失败')
            e.data['sensorCheck']=control
            for code,text,kind in CASES:
                fields=dict(hook_event_name='UserPromptSubmit'if kind!='event'or code=='missing-text'else'PostToolUse',prompt=text)
                raw=json.dumps(fields,ensure_ascii=False).encode()
                d=dict(prompt=(text[:80]+'…'+text[-22:])if isinstance(text,str)and len(text)>160 else text,mode=kind,
                       event=fields['hook_event_name'],inputSha256=hashlib.sha256(raw).hexdigest())
                expected='查教材索引并返回候选定位。'
                if kind=='original':expected+='仅限原书，排除个人资料，不能建议公网或附带教学摘要。'
                if kind in ('personal','offline-personal'):expected+='明确提醒排除个人资料。'
                if kind in ('offline','offline-personal'):expected+='明确提醒不联网。'
                if kind in NOBOOK:expected='不返回课程提示，不打开教材目录和模型索引。'
                if kind in ('block','event'):expected+='连匹配词表也不应打开。'
                issues=[]
                res=subprocess.run([str(HOST),'--root',folder,'context'],cwd=root,env=env,input=raw,capture_output=True,timeout=40)
                trace=audit()
                opened={v for v,action in trace if action in ('read','open')};d.update(exit=res.returncode,observed=trace,bytes=len(res.stdout),errorBytes=len(res.stderr))
                if res.stderr or res.returncode:issues.append('程序执行异常')
                if any(not key.startswith('data/')or event in ('create','modify')for key,event in trace):issues.append('访问个人目录或发生写入')
                if kind in NOBOOK:
                    if res.stdout or opened&{'data/library.json','data/models.json'}:issues.append('误用教材索引')
                    if kind in ('block','event')and opened:issues.append('拒绝后仍读词表或索引')
                else:
                    if not {'data/library.json','data/models.json','data/scope.json'}<=opened:issues.append('未读取所需索引')
                    try:body=json.loads(res.stdout)['hookSpecificOutput']
                    except Exception:body={}
                    snippet=body.get('additionalContext','')
                    d.update(firstLine=snippet.splitlines()[0]if snippet else'',outputSha256=hashlib.sha256(res.stdout).hexdigest(),
                        candidates=re.findall('候选 (B[1-5]-P[0-9]+)',snippet),summary='教学摘要'in snippet,public='公开资料'in snippet,exclude='excludePersonal=true'in snippet)
                    if not snippet or body.get('hookEventName')!='UserPromptSubmit' or not d['candidates']:issues.append('缺课程定位')
                    if kind in PROTECTED and not d['exclude']:issues.append('未明确排除个人资料')
                    if kind=='original' and (d['public']or d['summary']or '原文'not in snippet or '原图'not in snippet):issues.append('限定原文仍建议其他来源或未限定依据')
                    if kind in ('offline','offline-personal')and(d['public']or '不联网'not in snippet):issues.append('离线要求未传达')
                d['issues']=issues
                if issues:print(code,issues,flush=True)
                e.record('hook/'+code,expected,d,not issues,'P1','隔离目录只复制课程索引和空白占位文件。按记录中的事件类型和完整固定输入向 context 标准输入传入 JSON，并检查 inotify 记录。')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
