"""Render the live teaching scenes at an exact sampling interval. Keeps each
stored trajectory sample and its displayed readings. No tweening of atoms.
"""
from tools.screens import launch,page,sync_playwright,url
from pathlib import Path
from PIL import Image
import io,math,time,json,base64,subprocess,sys,os,re
D=Path('dist/data/media');F=Path('work/films');F.mkdir(exist_ok=True)
lib=json.load(open('dist/data/library.json'))
assets={s['id']:s for s in lib['assets']}
modes=json.load(open('src/paths.json'))['modes']
names=['沿键正碰','倾斜碰撞','垂直侧碰','低能正碰','偏心碰撞']
animations={
 'balance':('合成氨的动态平衡','700 K　·　10 bar　·　起始 1 mol N₂、3 mol H₂','理想气体模型。曲线示意氨的物质的量分数随相对时间的变化，读数对应未加催化剂的体系。','eqPlay',10),
 'ph':('强酸强碱滴定','0.1000 mol/L NaOH 滴定 25.00 mL 0.0940 mol/L 盐酸','25 ℃，混合体积按体积之和计算。滴速和酚酞颜色为示意。等量点与滴定终点应区分。','phPlay',None),
 'cell':('双液铜锌原电池','锌极氧化　·　铜极还原　·　KCl 盐桥','微观示意。电子沿外电路从锌极流向铜极。溶液中靠离子迁移导电。粒子路径、速度和时间为示意。','cellPlay',20),
 'cell/electrolysis':('电解熔融氯化钠','阳极氧化　·　阴极还原　·　体系不含水','微观示意。熔盐中由离子迁移导电。粒子路径、速度和时间均为示意。电流效率按 100% 计算。','cellPlay',20),
 'ions':('氯化银的沉淀反应','AgNO₃ 与 NaCl 的物质的量之比为 1∶1','微观示意。每个符号代表等物质的量。粒子路径、速度和时间仅用于说明配比，忽略微量溶解。','mixPlay',7)
}
for i,m in enumerate(modes):
 key='motion'+('/'+str(i) if i else '')
 animations[key]=('Cl· 与 H₂　/　'+names[i],f"初始相对平动能 {m['kinetic']} kJ/mol　·　初始取向 {m['tilt']}°　·　碰撞参数 {round(m['impact']*100)} pm",
  '微观示意。G3 势能面上的经典计算轨迹，非实测。时间为模拟时间，球径示意，连线不表示键级。','trajPlay',len(m['frames']))
# Control the real app's rAF clock, using one call per captured simulation step.
clock="""(()=>{
 let t=30000, jobs=new Map, key=0
 window.requestAnimationFrame=f=>{jobs.set(++key,f);return key}
 window.cancelAnimationFrame=k=>jobs.delete(k)
 window.tickFilm=delta=>{t+=delta;const now=jobs;jobs=new Map;for(const cb of now.values())cb(t)}
})()"""
style="""
:root{font-size:21px}header,.demoHead,.controlD,.dTitle,.dFoot,.pHSlide,.trajSlider,#notify,#ink{display:none!important}
#app.demos{display:flex;flex-direction:column;width:100vw;height:100vh;gap:0;padding:25px 48px 21px;background:white;color:#163048}
#app .dGrid{display:flex;flex:1;border:none;gap:0;min-height:0;overflow:visible}
#app .demoDisplay{flex:1;min-width:0;min-height:0;overflow:visible;border:none;border-radius:0;box-shadow:none;padding:14px 6px;gap:0}
.filmTitle,.filmFoot{display:flex;align-items:baseline;gap:15px;justify-content:space-between;padding-bottom:14px;border-bottom:2px solid #d4e6e7}
.filmTitle h1{font-size:33px;font-weight:700;letter-spacing:.02em;color:#193549}
.filmTitle h1:before{content:"";display:inline-block;width:7px;height:30px;vertical-align:-3px;background:#01816e;margin-right:16px}
.filmTitle b{font-size:21px;font-weight:500;color:#285b65}
.filmFoot{font-size:19px;color:#476072;border:none;border-top:2px solid #d4e6e7;padding:13px 0 0}
.filmFoot b{font-weight:600;color:#025d57}
#app .trajReadouts{font-size:22px}
#app .trajMain{gap:0}
#app .stageD{gap:12px}
#app .stageD .readouts{margin-top:0}
#app .stageD text{font-family:"Segoe UI","Noto Sans CJK SC","Microsoft YaHei",sans-serif}
#app #energyPlot{width:100%;padding:0 3vw}
#app .stageD svg{overflow:visible}
#app .cellData{font-size:22px}
"""
setup="""([title,condition,note,source])=>{
 const app=document.querySelector('#app')
 const make=(name,text)=>{const k=document.createElement(name);k.textContent=text;return k}
 const head=make('div','');head.className='filmTitle';head.append(make('h1',title),make('b',condition))
 const foot=make('div','');foot.className='filmFoot';foot.append(make('span',note),make('b',source))
 app.prepend(head);app.append(foot);window.tickFilm(0);window.tickFilm(0)
}"""
step="""([frame,trajectory,fps,duration])=>{
 const q=s=>document.querySelector(s)
 if(trajectory){
  const el=q('#trajAt')
  el.value=frame
  el.dispatchEvent(new Event('input'))
  tickFilm(1000/fps)
  return ['#trajClock','#trajState','#distCl','#distH','#potE','#kinE','#allE'].map(x=>q(x).textContent)
 }
 // Retain the initial state. Allow a sub-nanosecond margin only on the
 // exact final tick so cumulative floating-point error cannot add a frame.
 tickFilm(frame===0?0:1000/fps+(duration&&frame===duration*fps?1e-7:0))
 let end=!q('.dFoot').textContent.includes('暂停')
 return [end,q('.readouts,.cellData,.ionTally')?.innerText||'',q('#pHAmount,#mixProgress')?.value||'']
}"""
def configure(t,k):
 name,condition,note,btn,duration=animations[k]
 id='demos/'+k
 t.goto(url+'#'+id);t.wait_for_function('key=>document.querySelector("main").dataset.visual===key',arg=id,polling=100,timeout=10000)
 t.add_style_tag(content=style)
 source={'ph':'选择性必修 1 · 第 135 页','balance':'选择性必修 1 · 第 84 页','cell':'选择性必修 1 · 第 14 页','cell/electrolysis':'选择性必修 1 · 第 24 页','ions':'必修第一册 · 第 61 页'}.get(k,'选择性必修 1 · 第 78–79 页')
 t.evaluate(setup,[name,condition,note,source])
 t.evaluate('document.fonts.ready')
 t.wait_for_timeout(190)
 t.evaluate('tickFilm(0);tickFilm(0)')
 clip=t.evaluate("""()=>['#app','.stageD','.demoDisplay','.filmTitle','.filmFoot'].map(sel=>{let x=document.querySelector(sel);return [sel,x.scrollWidth-x.clientWidth,x.scrollHeight-x.clientHeight]})""")
 if any(max(d[1:])>6 for d in clip):raise ValueError((k,clip))
def capture(client):
 return base64.b64decode(client.send('Page.captureScreenshot',{'format':'jpeg','quality':97,'fromSurface':True,'captureBeyondViewport':False,'optimizeForSpeed':True})['data'])
def progress(t,k,i,fps):
 motion=k.startswith('motion')
 values=t.evaluate(step,[i,motion,fps,animations[k][-1]])
 if motion:
  m=modes[int(k.split('/')[-1]) if '/'in k else 0]
  a=m['frames'][i]
  for x,y,measured in [(0,1,values[2]),(1,2,values[3])]:
   calc=100*math.hypot(a[x*2]-a[y*2],a[x*2+1]-a[y*2+1])
   assert abs(float(measured.split(' ')[0])-calc)<=.05001,(k,i,measured,calc)
  assert abs(float(values[6])-m['kinetic']-m['frames'][0][6])<.006
  assert abs(float(values[0].split('/')[0].split()[-1])-i*m['step'])<.051
 return values
def sample(t,k,client):
 fps=48 if k.startswith('motion') else 24
 t.evaluate('(x)=>document.querySelector("[data-act="+x+"]").click()',animations[k][3])
 i=0
 for j in range(3):
  if k.startswith('motion'):
   i=[0,modes[int(k.split('/')[-1]) if '/'in k else 0]['pivot'],animations[k][-1]-1][j]
   progress(t,k,i,fps)
  else:
   for _ in range([1,82,720][j]):
    r=progress(t,k,i,fps);i+=1
    if r[0]:break
  path=F/(k.replace('/','_')+'-'+str(j)+'.jpg')
  path.write_bytes(capture(client))
 print('trial',k,flush=True)

def render(t,k,client):
 key=assets['demos/'+k]['key'];file=F/(key+'.mp4')
 since=time.monotonic()
 motion=k.startswith('motion');fps=48 if motion else 24
 cmd=subprocess.Popen(['ffmpeg','-hide_banner','-y','-loglevel','error','-f','image2pipe','-vcodec','mjpeg','-framerate',str(fps),'-threads','2','-i','-','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv',
   '-c:v','libx264','-preset','veryfast','-crf','16','-threads','2','-pix_fmt','yuv420p','-profile:v','high','-level','4.1','-movflags','+faststart','-colorspace','bt709','-color_range','tv','-an',str(file)],stdin=subprocess.PIPE)
 values=[]
 try:
  if not motion:t.evaluate('(x)=>document.querySelector("[data-act="+x+"]").click()',animations[k][3])
  n=animations[k][-1] if motion else fps*37
  for i in range(n):
   r=progress(t,k,i,fps)
   values.append(r)
   raw=capture(client)
   if i==0:cmd.stdin.write(raw*round(fps*.85))
   cmd.stdin.write(raw)
   if i%180==0:print(k,i,'of',n,flush=True)
   if not motion and r[0]:break
  if not motion:
   assert values[-1][0] and i>fps*5,(i,values[-1])
   if animations[k][-1]:assert i==fps*animations[k][-1],(k,i)
   if k in ('ph','ions'):assert values[0][2]=='0' and values[-1][2]==('50' if k=='ph' else '100')
   if k=='ph':assert {'23.49','23.5','23.51'}<=set(v[2]for v in values)
   if k=='balance':assert values[0][1].splitlines()[1]=='0.00%'
   if k.startswith('cell'):assert all(float(n)==0 for n in re.findall(r'\d+\.\d+',values[0][1]))
  cmd.stdin.write(raw*round(fps*1.35))
 finally:
  cmd.stdin.close();rc=cmd.wait()
 assert rc==0
 expected=len(values)+round(fps*.85)+round(fps*1.35)
 streams=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(file)]))['streams']
 assert len(streams)==1 and streams[0]['codec_name']=='h264'and int(streams[0]['nb_frames'])==expected
 (F/(key+'.json')).write_text(json.dumps(dict(id='demos/'+k,frames=values,fps=fps,preroll=round(fps*.85),size=file.stat().st_size),ensure_ascii=False))
 file.replace(D/(key+'.mp4'))
 print(k,len(values),round(time.monotonic()-since,1),flush=True)
if __name__=='__main__':
 with sync_playwright()as p:
  browser=launch(p)
  for k in [x for x in sys.argv[1:]if not x.startswith('--')]or list(animations):
   if not '--trial'in sys.argv and not '--force'in sys.argv and (D/(assets['demos/'+k]['key']+'.mp4')).exists():continue
   t=page(browser,1440,810);t.add_init_script(clock);client=t.context.new_cdp_session(t)
   try:
    configure(t,k)
    if '--trial'in sys.argv:sample(t,k,client)
    else:render(t,k,client)
   finally:t.close()
  browser.close()

