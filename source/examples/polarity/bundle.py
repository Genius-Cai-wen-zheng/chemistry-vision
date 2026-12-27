"""Join the exact MCP-provided HTML bytes. One script shell per offline file."""
from kit import *
import base64,re,subprocess,hashlib
def b64(buf):return base64.b64encode(buf).decode()
def datauri(name):
 ext=name.split('.')[-1]
 return 'data:image/'+('svg+xml' if ext=='svg' else ext)+';base64,'+b64((output()/name).read_bytes())
def symbols():
 return json.loads(subprocess.check_output(['node','-e',"""
 const l=require('lucide')
 const svg=id=>'<svg viewBox="0 0 24 24" fill="none" aria-hidden="true" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+l[id].map(([tag,a])=>'<'+tag+' '+Object.keys(a).filter(k=>k!=='key').map(k=>k+'="'+a[k]+'"').join(' ')+'/>').join('')+'</svg>'
 console.log(JSON.stringify(Object.fromEntries('Grid2x2 BookOpen PenLine Undo2 Eraser Maximize ChevronLeft ChevronRight X Play Expand'.split(' ').map(k=>[k,svg(k)]))))
 """]))
icons=symbols()
source=load('lesson.json')
art={k:datauri(v) for k,v in {'charge':'F-B4-P58-1.png','experiment':'F-B4-P57-1.png','pairs':'V10-S05.svg'}.items()}
payload={};titles={};shell=None;check={}
for j in [1,2,3,4,5,6,8,9,10,11]:
 f=output()/('V%02d.html'%j)
 raw=f.read_bytes();a=raw.index(b'id="visual-data"');b=raw.index(b'>',a)+1;c=raw.index(b'</script>',b)
 data=json.loads(raw[b:c])
 assert j<9 or data.get('states')
 if not shell:shell=raw[:b],raw[c:]
 payload[j]=b64(raw[b:c]);titles[j]=data['asset']['name']
 assert shell[0]+base64.b64decode(payload[j])+shell[1]==raw
 check[j]=dict(file=f.name,id=data['asset']['id'],sha256=hashlib.sha256(raw).hexdigest())
js=load('lesson.json')['pages']
js[0]['cues'][0]='本课共 35 分钟。先让学生凭结构式猜想，最后回到液流实验。'
js[3]['cues'][0]='转动模型，4 分钟。点“打开三维测量”，再点“测量”，依次轻点 H、C、H。'
js[7]['cues'].append('先复位，再开启批注。收笔后笔迹与当前观察角度一同保留。想转动时点“隐藏批注，继续转动”，点“恢复批注”会回到绘图时的姿态。')
js[4]['cues'][0]='数电子对，5 分钟。观察并排的模型，点“显示孤电子对”，再点“隐藏孤电子对”比较分子形状。'
for idx in [2,10]:js[idx]['cues'].append('补充阅读　Ziaei-Moayyed 等，2000，液流偏转对照实验，doi.org/10.1021/ed077p1520。')
js[5]['cues'][-1]=js[5]['cues'][-1].split('配套文件')[0]+'交互中请按分子式认清两侧。'
for j,v in enumerate(js):
 v['cues']=[s.replace('学生作答后，单击空白处显示箭头图。','学生作答后，点击“看箭头图”查看两个箭头。').split('若演示软件')[0] for s in v['cues'] if 'V0' not in s or s.startswith('模型直接由')]
 v['cues']=[s.split('配套文件为')[0] for s in v['cues']if s]
data=dict(pages=js,art=art,entries=payload,template=list(map(b64,shell)),titles=titles,ico={'expand':icons['Expand'],'play':icons['Play']})
shell=(cwd/'slide.html').read_text()
html=re.sub('__ICON_([A-Za-z0-9]+)__',lambda m:icons[m[1]],shell).replace('__CSS__',(cwd/'slide.css').read_text()).replace('__CODE__',(cwd/'slides.js').read_text()).replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
f=Path('output/Polarity-Live.html')
f.write_text(html)
save('live-manifest.json',dict(components=check,file=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
print(f,f.stat().st_size)
