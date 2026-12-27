"""Check actual image, SVG, step and MP4 media selected by the published library.
Does not trust unreferenced or retired files as test inputs.
"""
from pathlib import Path
from collections import Counter,defaultdict
import math,os,re,sqlite3,json,hashlib,subprocess,xml.etree.ElementTree as ET
from PIL import Image
from evidence import DIST,read,sha,dump,cmdline,Evidence
from checks import require

BAD=re.compile(r'(?<![A-Za-z])(?:undefined|NaN|Infinity)(?![a-zA-Z])')
def imagecheck(f):
    with Image.open(f) as im:
        im.load();require(im.format=='WEBP' and min(im.size)>=12,'图片不完整')
        if im.mode=='RGBA':
            alpha=im.getchannel('A');require(alpha.getbbox() is not None,'全透明图片')
        v=im.convert('RGB');ranges=v.getextrema()
        require(max(b-a for a,b in ranges)>15,'图片接近空白')
        return {'size':list(im.size),'sha256':sha(f)}
def svgcheck(f):
    text=f.read_text();svg=ET.fromstring(text)
    require(svg.tag.endswith('svg') and svg.attrib.get('viewBox'),'矢量图根元素错误')
    require(not BAD.search(text),'矢量图存在未定义值')
    for n in svg.iter():
        require(n.tag.rsplit('}',1)[-1]not in ('script','foreignObject'),'非独立图形元素')
        for k,v in n.attrib.items():
            if k.endswith('href'):require(v.startswith(('#','data:')),'外部图像链接')
            if 'url(' in v:require(not re.search(r'url\(\s*(?:https?:|//|file:)',v),'外部载入')
    return {'viewBox':svg.attrib['viewBox'],'sha256':sha(f)}

from movie_stream import moviecheck

def load_prior(report):
    # Only complete, first-generation decodes qualify. Vector data, questions,
    # SQL, referenced paths and application versions are always checked anew.
    if not report:return {},{},{}
    report=Path(report)
    meta=read(report)
    require(meta['versionAtStart']==meta['versionAtFinish'],'旧版完整解码记录版本变化')
    require(not meta.get('videoReuse')and '--static-only'not in meta['command'] and '--no-decode'not in meta['command'],'不接受跳过解码或重复转用的记录')
    require(meta['counts']=={'通过':len(meta['cases'])}and all(c['conclusion']=='通过'for c in meta['cases']),'不接受未通过的旧版解码记录')
    records={};images={}
    def remember(name,d):
        require(len(d['size'])==2 and min(d['size'])>=12 and len(d['sha256'])==64,'图像证据不完整')
        require(images.setdefault(name,d)==d,'图像记录重复而不一致')
    for c in meta['cases']:
        for step in c['actual']['frames']:
            remember(Path(step['preview']).name,step['thumbnail'])
        for name,v in c['actual']['media'].items():
            if name.endswith('.webp'):remember(name,v)
            if not name.endswith('.mp4'):continue
            require(v['codec_type']=='video' and v['codec_name']=='h264'and v['pix_fmt']=='yuv420p' and int(v['nb_frames'])>5 and v['width']>=600 and v['height']>=360,'旧视频元数据异常')
            require(v['samples']>=v['distinct']>=2 and v['minLight']>9 and v['minRange']>12 and len(v['sha256'])==64,'旧视频缺少逐帧记录')
            require(name not in records,'旧视频记录不唯一')
            records[name]=v
    require(len(records)==meta['inventory']['byType']['.mp4']>0,'完整解码记录不全')
    require(len(images)==meta['inventory']['byType']['.webp']>0,'图像逐件记录不全')
    return records,images,dict(imageFiles=len(images),matchedImages=0,newImages=0,priorSha256=sha(report),priorVersion=meta['versionAtStart'],priorProbe=meta['probeSha256']['media.py'],
                        files=len(records),matched=0,reDecoded=0,scope='仅沿用相同文件名且完整 SHA-256 匹配的视频和 WebP。SVG、分步及库数据一律重检。')

def run(o):
    if hasattr(os,'nice'):os.nice(10)
    base=DIST/'data';root=base/'media';lib=read(base/'library.json')
    e=Evidence('static-media' if o.static_only else 'media',o.out,[base/'library.json',base/'chemistry.sqlite'])
    prior,images,proof=load_prior(o.reuse_decoded)
    if prior:
        e.files.append(o.reuse_decoded.resolve())
        e.data['input']=e.fingerprints();e.data['videoReuse']=proof
    db=sqlite3.connect((base/'chemistry.sqlite').as_uri()+'?mode=ro',uri=True)
    stepdb=defaultdict(list)
    for k,*v in db.execute('select * from states order by visual,seq'):stepdb[k].append(v)
    db.close()
    assets={a['id']:a for a in lib['assets']}
    total=Counter();names=set();count=0
    e.data['scope']='仅统计当前清单指向的文件。图像逐文件解码，SVG 结构和离线依赖，分步图说明与 SQL 逐字段比对。'+('完整解码 MP4，亮度及动态性按每秒两帧抽样。'if not o.no_decode else 'MP4 只检查封装与编码。')
    if o.static_only:e.data['scope']='只检静态资源和 SQLite 步骤，不含视频。不能用于完整媒体结论。'
    if prior:e.data['scope']='当前目录的 SVG、静态步骤与数据库全部重检。WebP 和视频逐文件查验 SHA-256，与上一批独立完整解码记录相同的原件沿用该次图像和逐帧视频解码及每秒两帧的明暗、动态检查，摘要不同则重新完整解码。'
    def check(name):
        f=root/name
        require(f.is_file() and f.stat().st_size>50,'缺文件 '+name)
        names.add(name)
        if f.suffix=='.webp':
            if name in images and sha(f)==images[name]['sha256']:
                proof['matchedImages']+=1
                return {**images[name],'decodedIn':proof['priorVersion']['build']}
            if prior:proof['newImages']+=1
            return imagecheck(f)
        if f.suffix=='.svg':return svgcheck(f)
        if f.suffix=='.mp4':
            if name in prior and sha(f)==prior[name]['sha256']:
                proof['matched']+=1
                return {**prior[name],'decodedIn':proof['priorVersion']['build'],'fromReport':proof['priorSha256']}
            if prior:proof['reDecoded']+=1
            return moviecheck(f,not o.no_decode)
        return dict(size=f.stat().st_size,sha256=sha(f))
    for idx,(k,a)in enumerate(assets.items()):
        key=a['key'];n=a.get('stepCount',0);formats=a['formats']
        d={'name':a['name'],'key':key,'formats':formats,'media':{},'frames':[]};ok=True
        try:
            files=[key+'.webp',key+'.thumb.webp']
            for extension in ('glb','mp4','svg'):
                if extension=='mp4' and o.static_only:continue
                if extension in formats:
                    if a['kind']=='compare' and extension=='glb':
                        files.extend(assets['lab/mol/'+v]['key']+'.glb'for v in k.split('/')[2:])
                    else:files.append(key+'.'+extension)
            if n:files.append(key+'.steps.json')
            for filename in files:d['media'][filename]=check(filename)
            require(len(stepdb[k])==n and ('steps'in formats)==bool(n),'分步条目数量不符')
            if n:
                series=read(root/(key+'.steps.json'))
                require(len(series)==n,'JSON 分步数量不符')
                count+=n
                for j,(t,dbrow)in enumerate(zip(series,stepdb[k]),1):
                    stem=key+f'.s{j:02}'
                    seq,name,parameters,stats,explanation,caption,preview,svg,source,question=dbrow
                    require(source==(t.get('source')or a['source']),'分步出处错误 '+str(j))
                    require((question or '')==(t.get('question')or a.get('question')or ''),'分步问题与数据库不一致 '+str(j))
                    require((seq,name,explanation,caption)==(j,t['name'],t['explanation'],t['caption']),'分步标题、讲解或图题不符 '+str(j))
                    require(json.loads(parameters)==t['parameters'] and json.loads(stats)==t['stats'],'分步参数或读数与数据库不符 '+str(j))
                    require(preview=='data/media/'+stem+'.webp','分步图路径错误')
                    require(not BAD.search(str([name,caption,explanation,t['stats']])),'分步文字出现未定义值')
                    row={'seq':j,'name':name,'source':source,'question':question,'caption':caption,'preview':preview,'thumbnail':check(stem+'.webp')}
                    if svg:
                        require(svg=='data/media/'+stem+'.svg','矢量分步图路径错误')
                        row['svg']=check(stem+'.svg')
                    if k.startswith('demos/organic/'):
                        require('微观示意' in explanation,'导出的反应图缺微观示意')
                        if j==3:require(caption==a['reaction']['equation'],'分步图反应式与课件不符')
                    d['frames'].append(row)
        except Exception as ex:
            d['error']=str(ex)[:420];ok=False
            print('failed',k,d['error'],flush=True)
        if ok:total.update(v for v in formats if not(o.static_only and v=='mp4'))
        expected='静态资源可读，步骤含来源和问题，逐条与数据库一致。' if o.static_only else '目录声明的图片、模型、视频及分步资源存在且可读，分步信息与 SQLite 一致。'
        e.record('media/'+k,expected,d,ok,'P0',
               steps='在 data/library.json 查 '+k+'，按文件键 '+key+' 检查 data/media 与 data/chemistry.sqlite。')
        if idx%40==0:
            print('progress',idx,len(assets),len(names),count,flush=True)
            dump(e.out/(e.name+'-progress.json'),dict(processed=idx+1,files=len(names),frames=count))
    e.data['inventory']=dict(referenced=len(names),byType=dict(Counter(Path(f).suffix for f in names)),formats=dict(total),frames=count,
              unreferenced=[p.name for p in root.iterdir()if p.is_file() and p.name not in names])
    if prior:
        require(proof['matched']+proof['reDecoded']==e.data['inventory']['byType']['.mp4'],'视频并非逐件核验')
        require(proof['matchedImages']+proof['newImages']==e.data['inventory']['byType']['.webp'],'图像并非逐件核验')
        print('videoReuse',proof,flush=True)
    e.save()

if __name__=='__main__':
    p=cmdline();g=p.add_mutually_exclusive_group();g.add_argument('--no-decode',action='store_true')
    g.add_argument('--static-only',action='store_true',help='只核对静态资产和数据库。输出 static-media.json，不列入完整汇总。')
    g.add_argument('--reuse-decoded',type=Path,help='指定完整的先前 media.json，仅复用文件名与 SHA-256 均相同的 MP4 与 WebP 解码实测。')
    run(p.parse_args())
