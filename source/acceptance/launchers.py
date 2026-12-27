"""Check shipped command targets, then actually start the matching Linux service.
Only local product GET requests in temporary, empty classroom roots. No installer,
registration, authoring API or live user's personal documents are accessed.
"""
from pathlib import Path
from contextlib import contextmanager
from urllib.parse import urlsplit
from urllib.request import build_opener,ProxyHandler
import re,os,struct,subprocess,select,tempfile,time,shutil
from evidence import HOST,DIST,Evidence,cmdline,sha
from checks import require
from lesson_files import digest
ROUTES={'01-打开化学视界.cmd':('lab','/#lab'),'10-希沃课堂演练.cmd':('rehearsal','/#rehearsal'),
        '11-分子的空间结构与极性.cmd':('example','/examples/polarity.html')}
@contextmanager
def serve(folder,flag,info):
    started=time.monotonic()
    with subprocess.Popen([str(HOST),'--root',str(folder),'serve','--no-open','--'+flag],
            cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(os.environ,GOMAXPROCS='2'))as process:
        try:
            text=b''
            while not re.search(rb'http://127\.0\.0\.1:\d+/[^\s]*\n',text):
                require(time.monotonic()-started<50,'服务未返回可用地址')
                if not select.select([process.stdout],[],[],1)[0]:continue
                data=os.read(process.stdout.fileno(),4096)
                require(data,'服务未能保持运行')
                text+=data
            info['printedAddressMs']=round((time.monotonic()-started)*1000,1)
            u=urlsplit(re.search(rb'http://127\.0\.0\.1:\d+/[^\s]*',text)[0].decode())
            require(u.hostname=='127.0.0.1'and u.scheme=='http'and u.port,'本机服务地址错误')
            info.update(host=u.hostname,route=u.path+('#'+u.fragment if u.fragment else ''))
            yield u.scheme+'://'+u.netloc
        finally:
            if process.poll()is None:process.terminate()
            try:process.wait(8)
            except subprocess.TimeoutExpired:process.kill();process.wait(5)
def run(o):
    exe=DIST/'chemview.exe'
    e=Evidence('launchers',o.out,[HOST,exe,*[DIST/k for k in ROUTES],*[DIST/k for k in ('app.js','index.html','app.css','examples/polarity.html','examples/preview.pdf','examples/plan.docx','examples/powerpoint.zip')]])
    e.data['scope']='Windows 批处理检查文件、命令及目标程序格式。Linux 使用快照内可执行程序隔离启动同一服务，核对本机返回地址、内容和 MIME。地址出现耗时不等同于可交互耗时。未在 Windows 执行 EXE。'
    if exe.is_file():
        data=exe.read_bytes()
        at=struct.unpack_from('<I',data,60)[0];machine=struct.unpack_from('<H',data,at+4)[0]
        e.record('dist/chemview.exe','Windows 教室包的目标程序存在且为 64 位 PE 格式。',dict(machine=hex(machine),size=len(data),sha256=sha(exe)),
            data[:2]==b'MZ'and data[at:at+4]==b'PE\0\0'and machine in (0x8664,0xaa64),'P0','只读检查压缩包内的 chemview.exe 文件与类型。')
    else:e.record('dist/chemview.exe','核对授课程序与 Windows 入口。','此快照没有 Windows 程序。','待实机验证')
    client=build_opener(ProxyHandler({}))
    for name,(mode,path)in ROUTES.items():
        launcher=DIST/name
        if launcher.is_file():
            cmd=launcher.read_text(encoding='utf-8-sig')
            ok=('" %~dp0chemview.exe"'.replace('" ','"')+' serve --'+mode in cmd and 'pushd "%~dp0"'in cmd)
            e.record('dist/'+name,'命令以课件目录为工作目录，启动相对路径下的播放器和正确入口。',dict(sha256=sha(launcher),text=cmd),ok,'P0','查看随包命令行和对应的 Linux 服务路由。')
        else:e.record('dist/'+name,'查看对应 Windows 授课入口。','此快照未包含批处理脚本。','待实机验证')
        item=dict(expectedPath=path,files={})
        try:
            with tempfile.TemporaryDirectory(dir=e.out)as dirpath:
                folder=Path(dirpath)
                for d in ('examples','data','books','pages','previews'):(folder/d).symlink_to(DIST/d,target_is_directory=True)
                for k in ('index.html','app.js','app.css'):shutil.copyfile(DIST/k,folder/k)
                for k in ('教案','课件','题库','个人资料'):(folder/k).mkdir()
                with serve(folder,mode,item)as base:
                    require(item['route']==path,'实际入口错误')
                    targets=['index.html','app.js','app.css']if mode!='example'else['examples/polarity.html','examples/preview.pdf','examples/powerpoint.zip','examples/plan.docx']
                    for file in targets:
                        endpoint='/'if file=='index.html'else '/'+file
                        with client.open(base+endpoint,timeout=30)as reply:
                            expected=(DIST/file).read_bytes()
                            if file=='index.html':expected=expected.replace(b'<body>',b'<body data-local="chemview">',1)
                            body=reply.read()
                            item['files'][file]=dict(status=reply.status,length=len(body),sha256=digest(body),mime=reply.headers.get_content_type())
                            require(reply.status==200 and body==expected,'服务响应与原文件不符 '+file)
                            if file.endswith('.html'):require(reply.headers.get_content_type()=='text/html','未按网页返回')
            ok=True
        except Exception as err:item['error']=str(err)[:300];ok=False
        e.record('work/chemview/serve/--'+mode,'服务能在隔离目录启动，访问仅指向本机，返回入口及静态资源与指定版本一致。',item,ok,'P0','使用独立临时目录启动 work/chemview --root 临时目录 serve --'+mode+' --no-open，读取终端给出的本机地址。')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
