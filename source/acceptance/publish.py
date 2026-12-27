"""Build the independent review package locally. No external publication."""
import argparse,collections,datetime,hashlib,json,os,re,shutil,sys,tempfile,zipfile
from pathlib import Path
from evidence import THIS,BASE,AUDIT,DIST,SRC,sha,read,dump
from run import fields
from field import IDS,PENDING
from checks import require
from ledger import ledger

TITLES={
 'service-speed':'真实本机服务启动','overlay-replay':'原图例遮挡按钮复查','cold-recheck':'自动模式随后三次启动','scope-boundary':'本机助手限定资料范围','organic-entry':'甲苯加氢第 3 步超时复查',
 'pen-noclick':'屏蔽兼容点击的故障注入','pen-guards':'中断与重复输入','pen-actions':'多点、键盘与本地书写','app-pen':'主课件及独立页画笔','app-fast':'画笔快速收笔',
 'launchers':'授课启动与本机服务','lesson-files':'示范课四种交付文件','lesson-touch':'示范课批注与旋转',
 'pen-repeat':'示范课重复书写','lesson-layout':'示范课缩放与读数','lesson-offline':'示范课离线播放',
 'step-html':'独立 HTML 的选步出处','printed-pages':'原题文字与续题','review-sources':'讲评原题与步骤引用',
 'textbook-examples':'题图与手性','fragment-touch-webgl':'晶体触测 WebGL','fragment-touch-auto':'晶体触测自动选择',
 'readouts-webgl':'双屏测量 WebGL','readouts-auto':'双屏测量自动选择',
 'solid-readings-webgl':'全部晶体与离子点选 WebGL','solid-readings-auto':'全部晶体与离子点选自动选择',
 'secondary':'七种晶体与原刊','material-values':'物态与原书读数','inline-export':'精简模型导出','inline-view':'本地三维嵌入',
 'inline-gestures-auto':'精简模型自动选择触控','inline-gestures-webgl':'精简模型 WebGL 触控','inline-gestures-canvas':'精简模型禁用 WebGL 触控',
 'ice-ih':'六方冰','lattice':'晶格来源','units':'GLB 单位与出处','step-pages':'分步跳页','step-references':'指定步骤导出',
 'crystal-pairs':'氧化镁、碳化硅、晶体碘与黑磷','models':'分子与晶体','crystals':'晶体学与物态','books':'教材与数据库','explore':'探究方程式',
 'reactions':'反应与条件','conditions':'卤代烃复验','board':'黑板原式核对','dynamics':'数值与轨迹',
 'semantics':'分子类别和构型','categories':'烃与卤代烃','monomer':'从链节反推单体',
 'browser-modes':'默认与关闭加速','diagram-labels':'结构与路线编号','renderer':'三维模式切换','depth-auto':'自动选择绘制','depth-canvas':'禁用 WebGL 后绘制','depth-webgl':'三维 WebGL','mesh':'自适应网格','library':'模型库缩略图','layout':'尺寸与按钮',
 'overlays':'图例与微调','crystal-touch':'晶体操作','panels':'分步画面比对','sweep':'逐页查看',
 'presentation':'导出与演示文稿','portable':'本地 HTML','field-export':'现场表单校验',
 'touch-auto':'自动选择触控','touch-canvas':'禁用 WebGL 后触控','touch-webgl':'手动优先 WebGL 触控','media':'媒体逐件检查','baseline':'独立基准',
 'on-site':'希沃真机','simulation':'桌面性能观察'}
KEY_SHOTS=set('''
sweep/lab_mol_artemether.png
sweep/lab_mol_S8.png
sweep/lab_solid_SO3-ion.png
sweep/lab_solid_ClO4-ion.png
readouts-auto/quartz-bridge.png
readouts-webgl/quartz-bridge.png
readouts-auto/quartz-labels.png
readouts-webgl/quartz-labels.png
readouts-webgl/NH3-1024x600.png
readouts-auto/H2O-960x540.png
fragment-touch-webgl/quartz-reading.png
fragment-touch-auto/quartz-reading.png
fragment-touch-webgl/SO3-ion-reading.png
inline-view/embedded-lab-mol-CH4.png
inline-view/embedded-lab-solid-SO3-ion.png
inline-view/embedded-lab-solid-quartz.png
inline-view/embedded-size-lab-mol-H2O-NH3-360x240.png
inline-view/embedded-parent-CH4.png
inline-view/embedded-fullscreen-CH4.png
inline-gestures-auto/methane.png
inline-gestures-webgl/pair-reset.png
diagram-labels/x5-gluepath-2.png
diagram-labels/x5-greenbrief-3.png
diagram-labels/x5-greenbrief-4.png
browser-modes/default.png
browser-modes/disabled.png
ice-ih/source.png
ice-ih/reset.png
lattice/Mg.png
lattice/graphite.png
sweep/demos_motion.png
layout/1024x600@1-lab_mol_H2O_NH3.png
layout/1024x600@1-demos_motion.png
depth-canvas/library.png
depth-canvas/HCl-0.png
depth-canvas/projection.png
depth-webgl/rotated-C6H6.png
overlays/lab_solid_BaTiO3@1024x600.png
conditions/organic-56.png
categories/chloroDiene.png
monomer/pair.png
crystal-touch/CO2-dry-sources.png
crystal-touch/BaTiO3-sources.png
board/written-34.png
dynamics/agcl-4-4.png
presentation/slide1.png
presentation/slide2.png
portable/iframe-back.png
portable/iframe-motion.png
touch-canvas/angle.png
renderer/auto.png
renderer/persistence.png
touch-auto/angle.png
touch-webgl/pinch.png
field-export/pending.png
'''.split())
def write_json(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':'))
def fingerprint(directory,path):
    src=directory/path
    require(src.resolve().is_relative_to(directory.resolve()) and src.is_file(),'旁证不存在 '+str(path))
    return sha(src)

def timing(name,data):
    rows=[];byid={q['id']:q for q in data['cases']}
    cold=byid['OFFLINE/lab/mol/H2O']['actual']
    stability=byid['STABILITY/lab-motion-lab']['actual'];events=data.get('simulatorTiming',{})
    for which,value,target,phrase in [
       ('OFFLINE',cold.get('launchToFirstRotationMs'),5000,'启动浏览器进程到水模型首次可旋转'),
       ('ROTATE',events.get('dragIntervalP95Ms'),33.3,'模拟拖动时 rAF 间隔 p95'),
       ('MOTION',stability.get('activeFrameP95Ms'),33.3,'播放基元反应时 rAF 间隔 p95')]:
        if value is None:continue
        rows.append(dict(id=name+'/'+which,severity='P2',expected=phrase+'，参考目标 ≤ '+str(target)+' ms。仅评价本次模拟。',
              actual=dict(valueMs=value,targetMs=target,request=data['requestedEngine'],engine=cold.get('canvas',{}).get('engine'),preference=data.get('preference'),browser=data['browser'],
                   scope='Linux 无头桌面进程，可能与后台作业共享 CPU。浏览器事件到帧的等待不等同于物理触控响应。'),
              evidence=name+'.json',steps=data['command'],conclusion='通过' if value<=target else '失败'))
    return rows
def record_type(name,item):
    if name=='baseline':return '基准'
    if name=='pen-noclick':return '附加反例'
    if name=='conditions' and item.startswith('guard/'):return '附加反例'
    if name=='field-export' and item.startswith('field-check/'):return '附加反例'
    if name=='service-speed' and item.endswith('/elapsed'):return '模拟性能'
    if name=='simulation' or (name=='cold-recheck' and not item.endswith('/lab/mol/H2O')):return '模拟性能'
    if name=='on-site':return '现场'
    return '项目'
def onsite(file):
    raw=read(file)
    require(not raw['hardwareConfirmed'] and all(c['conclusion']==PENDING for c in raw['cases']),'桌面表单不能替代现场记录')
    require({c['id']:c['severity']for c in raw['cases']}==IDS,'现场记录覆盖不全')
    rows=[]
    for c in raw['cases']:
        v={k:c[k] for k in ('id','severity','expected','steps','conclusion','resource','title','minute')}
        v['actual']='现场设备、实测数据及附件均未取得。'
        v['evidence']='待现场采集。流程见 SEEWOCHECK.md'
        rows.append(v)
    return rows
def synthetic(file):
    raw=read(file)
    require(len(raw)==38 and sum(x['expected']=='接受' for x in raw)==17,'独立基准数量不符')
    return [dict(id=r['id'],severity='P0',steps='python -B acceptance/baseline.py',
        expected=r['case']+'，预期'+('接受' if r['expected']=='接受'else '拒绝，'+r['expected']),
        actual=dict(result=r['actual'],values=r['data']),evidence='baseline.json',conclusion='通过' if r['ok']else '失败')for r in raw]

def collect(folder,interim):
    items={};missing=[];version=None;inputs={};probes={}
    def merge(store,values):
        for f,v in values.items():
            if not v:continue
            require(store.setdefault(f,v)==v,'输入版本交叉 '+f)
    optional=[k for k in ('cold-recheck','overlay-replay')if (folder/(k+'.json')).is_file()]
    for name in list(fields())+optional:
        f=folder/(name+'.json')
        if not f.is_file():
            missing.append(name);continue
        if name=='baseline':
            result=dict(cases=synthetic(f),command='python -B acceptance/baseline.py',
                scope='依据用户给出的坐标及故障描述独立重建 38 例。不含 Siri 原脚本，不算真实资产或真机成绩。')
        else:
            result=read(f)
            require(result.get('cases'),'检查没有产生条目 '+name)
            stamp=result.get('versionAtStart')
            if stamp:
                if version is None:version=stamp
                require(stamp==result.get('versionAtFinish')==version,'报告版本不一致 '+name)
            elif not interim:raise ValueError('报告缺版本 '+name)
            merge(inputs,result['input']);merge(probes,result.get('probeSha256',{}))
            require('build-changed'not in {r['id']for r in result['cases']},'运行中版本变化 '+name)
            require(result['counts']==dict(collections.Counter(r['conclusion']for r in result['cases'])),'报告统计不一致 '+name)
            if name.startswith('touch-'):
                items.setdefault('simulation',dict(cases=[],scope='只用于发现 Linux 性能风险，前端帧间隔不代替设备实测。'))['cases'].extend(timing(name,result))
            if name=='browser-modes':
                times=items.setdefault('simulation',dict(cases=[],scope='只用于发现 Linux 性能风险，前端帧间隔不代替设备实测。'))
                for c in result['cases']:
                    a=c['actual'];val=a.get('launchThroughRotationMs')
                    if val is None:continue
                    times['cases'].append(dict(id=c['id']+'/offline',severity='P2',expected='Linux 无头浏览器启动至初次触拖后画面改变，参考目标 ≤ 5000 ms',
                        actual=dict(valueMs=val,targetMs=5000,capability=a.get('capability'),flags=a['requestedFlags']),evidence=name+'.json',steps=c['steps'],conclusion='通过'if val<=5000 else'失败'))
            if name=='portable':
                cold=next(c for c in result['cases']if c['id']=='file/lab/mol/H2O')
                value=cold['actual'].get('coldToModelMs')
                if value is not None:
                    items.setdefault('simulation',dict(cases=[],scope='只用于发现 Linux 性能风险，前端帧间隔不代替设备实测。'))['cases'].append(
                        dict(id='portable/OFFLINE',severity='P2',expected='Firefox 断网启动到本地水模型可见，参考目标 ≤ 5000 ms。未测首次物理触摸。',
                             actual=dict(valueMs=value,targetMs=5000,browser=result['browser'],protocol='file:'),
                             evidence='portable.json',steps=result['command'],conclusion='通过'if value<=5000 else'失败'))
        items[name]=result
    require(interim or not missing,'缺少报告 '+str(missing))
    if 'field-export'in items:
        items['on-site']=dict(cases=onsite(folder/'field-export/unconfirmed.json'),scope='八项均须在课堂设备上独立复核。')
    if not interim:
        for key,digest in probes.items():require(sha(THIS/key)==digest,'复验脚本已变化 '+key)
        for f,digest in inputs.items():
            if f.startswith('dist/'):file=DIST/f[5:]
            elif f.startswith('src/'):file=SRC/f[4:]
            elif f in ('work/chemview','work/build/scene-version.json'):file=DIST.parent/f
            else:file=BASE/f
            if file.is_file() and not f.startswith('work/seewo-audit/'):
                require(sha(file)==digest,'文件已变化 '+f)
        require(version==read(DIST.parent/'work/build/scene-version.json'),'不同于当前构建')
        n=items['books']['inventory']
        require(n['assets']+1==len(items['sweep']['cases']) and len(items['media']['cases'])==n['assets'],'全量清单与页面、媒体数量不一致')
        assets={v['id'] for v in read(DIST/'data/library.json')['assets']}
        require(assets=={v['id']for v in items['sweep']['cases']if v['id']!='browser/session'},'打开页面与清单集合不一致')
        require({'media/'+k for k in assets}=={v['id']for v in items['media']['cases']},'媒体逐件检查与清单集合不一致')
        require('--no-decode'not in items['media']['command']and '--static-only'not in items['media']['command'],'完整汇总须逐件解码')
        require(items['units']['latticeSha256']==sha(folder/'lattice.json'),'单位与来源的界面记录不一致')
        require({k for k in assets if k.startswith('lab/solid/') or k.startswith('lab/mol/') and k.count('/')==2}=={v['id']for v in items['units']['cases']},'GLB 单位核验缺模型')
        crystalIDs={k+'/tap' for k in assets if k.startswith('lab/solid/')}
        for probe in ('solid-readings-auto','solid-readings-webgl'):
            rows=items[probe]['cases']
            require(crystalIDs=={v['id']for v in rows if v['id'].endswith('/tap')},'三维晶体点测缺少教学模型 '+probe)
            byID={row['id']:row for row in rows}
            for key in crystalIDs:
                if byID[key]['conclusion']=='通过':
                    require(all(key[:-4]+'/'+suffix in byID for suffix in ('numbers','labels','reset')),'缺少测量读数、标注或复位检查 '+key)
        compact=items['inline-export']
        for probe in ['inline-view','inline-gestures-auto','inline-gestures-canvas','inline-gestures-webgl']:
            inputsByName={Path(path).name:digest for path,digest in items[probe]['input'].items()}
            for row in compact['cases']:
                k=row['actual']['file']
                if probe=='inline-view' or k in ('V02.html','V04.html'):
                    require(inputsByName.get(k)==row['actual']['sha256'],'精简嵌入导出与播放文件不同 '+probe+'/'+k)
        refs=items['step-references']['inventory'];pages=items['step-pages']['inventory']
        require(refs['pagesChecked']==refs['states']==items['explore']['inventory']['SVG']and refs['assets']==n['kinds']['extra'],'实际步骤数或原页不一致')
        require(refs['otherPage']==pages.get('other',0)and refs['exported']==sum(pages.values()),'实际导出和复核数量不同')
        verify_links(items)
        require(items['explore']['inventory']['assets']==n['kinds']['extra'] and not items['explore']['outsideSvgScope'],'探究分步检查未完成')
        require(n['kinds']['extra']+1==len(items['panels']['cases']),'探究回放数量不同')
        for name in ['touch-auto','touch-canvas','touch-webgl']:
            row=next(r for r in items[name]['cases'] if r['id']=='STABILITY/lab-motion-lab')
            require(len(row['actual']['turns'])>=20 or row['conclusion']=='失败','不足 20 轮')
    return items,missing,version

def verify_links(items):
    # The links are exercised by three independent implementations. Require
    # identical (scene, step) membership and page identifiers, beyond counts.
    web,offline,exported,actual={},{},{},{}
    for c in items['step-pages']['cases']:
        for x in c['actual'].get('clicked',[]):
            key=c['id']+'@'+str(x['sequence'])
            web[key]=x['source']
            if 'imageSha256'in x:actual[key]=x['imageSha256']
    for c in items['step-html']['cases']:
        for x in c['actual'].get('steps',[]):
            offline[x['id']]=x['source']
            if x.get('imageSha256'):
                require(actual.get(x['id'])==x['imageSha256'],'浏览器与导出教材图像不同 '+x['id'])
    for c in items['step-references']['cases']:
        if c['id'].startswith('export/'):
            for x in c['actual']['steps']:exported[x['id']]=x['source']
    require(web and web==offline==exported,'课件、独立 HTML、选步导出的引用集合不一致')
    count=items['step-pages']['clicks'];other=items['review-sources']['inventory'];html=items['step-html']['inventory']
    require(count['step']==count['header']==len(web)and count['reset']==html['assets'],'实际跳页或复位不完整')
    require(count['reviews']==other['steps']==html['exercises'],'讲评核对不完整')
    for c in items['review-sources']['cases']:
        for x in c['actual'].get('states',[]):
            key=c['id']+'@'+str(x['no'])
            require(web.get(key)==x['original'],'讲评题页不符 '+key)
    for h in read(THIS/'regressions.json'):
        if h.get('probe')not in ('step-pages','review-sources')or h.get('priorVersion')!='4b5639afcae16c73':continue
        records=h['observed']if h['probe']=='step-pages'else h['observed']['steps']
        for x in records:
            key=h['id']+'@'+str(x['no'])
            require(web.get(key)==(x.get('source')or x.get('original')),'原跨页故障未复测 '+key)

def picture(src,target,name):
    key='images/'+name.replace('#','-')
    (target/'images').mkdir(exist_ok=True)
    shutil.copyfile(src,target/key)
    return key

def build(folder,target,interim,mesh_supplement=None,report=None,later_run=None,include_previous=False,native_review=None):
    data,missing,version=collect(folder,interim)
    supplements=[];native=();later=folder;priorNative=[]
    if native_review:
        from native_review import verify,NATIVE
        later,snapshotNew=[f.resolve()for f in native_review];native=NATIVE
        priorNative,extra=verify(folder,later,snapshotNew,data,target)
        supplements.append(extra)
    sources=ledger(target,data)
    if sources:supplements.append(sources)
    if mesh_supplement:
        require(interim and 'mesh'in missing,'网格补验仅适用于未启用新版网格的中间版')
        mesh=read(mesh_supplement)
        stamp=mesh['versionAtStart']
        require(stamp!=version and stamp==mesh['versionAtFinish'],'补验应单独记录在确定的其他构建上')
        require(mesh['counts']==dict(collections.Counter(r['conclusion']for r in mesh['cases'])),'补验计数异常')
        require(mesh['probeSha256']['mesh.py']==sha(THIS/'mesh.py'),'补验脚本已更新')
        out='mesh-'+stamp['build']+'.json'
        shutil.copyfile(mesh_supplement,target/out)
        supplements.append(dict(file=out,label='另版网格补验',version=stamp,counts=mesh['counts'],sha256=sha(target/out)))
    if later_run:
        require(interim and version['build']=='19296d3457a6d700','这组冰与跨页补验只附于当期阶段报告')
        from supplement import supplement
        supplements.append(supplement(target,later_run))
    if report:
        require(version['build']in report.read_text(encoding='utf-8'),'报告与构建号不匹配')
        shutil.copyfile(report,target/'REPORT.md')
        supplements.append(dict(file='REPORT.md',label='核查说明',sha256=sha(target/'REPORT.md')))
    records=[];metadata={};lookup={};counts=collections.Counter()
    archive=target/'raw.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as pack:
        snapshot=DIST.parent/'freeze.json'
        if snapshot.is_file():
            snap=read(snapshot)
            require(snap['version']==version,'冻结清单与报告的构建号不同')
            require(interim or snap['scope']=='full','完整汇总需包含所有媒体的冻结清单')
            pack.write(snapshot,'freeze.json')
        if native:
            from native_review import archive as pack_native
            pack_native(pack,folder,later,snapshotNew)
        provenance=folder/'unchanged.json'
        if provenance.is_file():
            source=read(provenance)
            require(source['version']==version and sha(snapshot)==source['afterSnapshotSha256'],'复验文件与归档指纹不一致')
            for k,info in source['reports'].items():
                require(info['sha256']==sha(folder/(k+'.json')),'未变更的测试记录与原验收记录不同 '+k)
            pack.write(provenance,'unchanged.json')
            shutil.copyfile(provenance,target/'unchanged.json')
            supplements.append(dict(file='unchanged.json',label='同构建逐文件复核',sha256=sha(provenance)))
        if include_previous:
            from archive40 import pack_previous
            pack_previous(pack)
        for path in ('review-sources','step-pages','step-html','lesson-touch','lesson-offline','pen-repeat','lesson-files','pen-guards','pen-actions','app-pen','app-fast','pen-noclick'):
            for pic in sorted((folder/path).glob('*.png')):
                pack.write(pic,pic.relative_to(folder).as_posix())
        for note in ['CONDITIONS.md','SEEWOCHECK.md','README.md']:
            if (THIS/note).is_file():pack.write(THIS/note,note)
        tests={f.name:sha(f) for f in sorted(THIS.glob('*.py')) if f.name!='personal_materials.py'}
        pack.writestr('script-sha256.json',write_json(tests))
        for f in sorted(THIS.rglob('*')):
            rel=f.relative_to(THIS)
            if f.is_file() and rel.parts[0] not in ('evidence','installer','__pycache__','personal_materials.py','PERSONAL.md') and f.suffix in ('.py','.html','.md','.txt','.json','.cif','.tsv'):
                if f.name=='REPORT.md'and (not report or report.resolve()!=f.resolve()):continue
                pack.write(f,'acceptance/'+rel.as_posix())
        if (folder/'presentation/iframe-test.html').exists():
            pack.write(folder/'presentation/iframe-test.html','iframe-test.html')
        if (folder/'inline-export/inline-iframe.html').exists():
            pack.write(folder/'inline-export/inline-iframe.html','inline-iframe.html')
        for name,result in data.items():
            if name in fields() or name in native or name in ('cold-recheck','overlay-replay'):
                rfile=(later if name in native else folder)/(name+'.json')
                pack.write(rfile,name+'.json')
                result['sourceSha256']=sha(rfile)
            else:
                pack.writestr(name+'.json',write_json(result))
            metadata[name]={k:v for k,v in result.items()if k not in ('cases','sessions','network')}
            for i,c in enumerate(result['cases']):
                kind=record_type(name,c['id'])
                require(c['conclusion'] in ('通过','失败',PENDING)and c['severity'] in ('P0','P1','P2'),'状态未知 '+c['id'])
                row={**c,'group':name,'type':kind,'seq':i+1}
                proof=c['evidence']
                if name.startswith('readouts-')and c['id'].startswith('lab/mol/H2O/NH3/')and c['id'].endswith('/labels'):
                    parent=c['id'].removesuffix('/labels')
                    proof=next((q['evidence']for q in result['cases']if q['id']==parent),proof)
                    row['evidence']=proof
                if name.startswith('solid-readings-') and c['id'].endswith(('/labels','/numbers')) and proof==name+'.json':
                    parent=c['id'].rsplit('/',1)[0]+'/tap'
                    proof=next((q['evidence']for q in result['cases']if q['id']==parent),proof)
                    row['evidence']=proof
                if isinstance(proof,str) and proof.endswith('.png'):
                    origin=later if name in native else folder
                    path=origin/proof
                    if path.is_file():
                        row['imageSha256']=fingerprint(origin,proof)
                        if proof in KEY_SHOTS or c['conclusion']=='失败' or proof.startswith(('service-speed/','overlay-replay/','depth-','board/','touch-','lesson-layout/','organic-entry/','lattice/','readouts-','fragment-touch-','solid-readings-','step-pages/','step-html/','review-sources/','lesson-touch/','lesson-files/','lesson-offline/','pen-repeat/','pen-actions/','pen-guards/','app-pen/','app-fast/','pen-noclick/')):
                            row['image']=picture(path,target,'after-'+proof.replace('/','-'))
                require((name,c['id'])not in lookup,'记录 ID 重复 '+name+'/'+c['id'])
                lookup[name,c['id']]=row
                records.append(row);counts[(kind,c['conclusion'])]+=1
        if 'field-export' in data:pack.write(folder/'field-export/unconfirmed.json','field-export/unconfirmed.json')
        history=read(THIS/'regressions.json')+priorNative
        for h in history:
            link=(h['probe'],h['id'])
            if link not in lookup and link[0]=='overlays' and ('overlay-replay',link[1])in lookup:
                link=('overlay-replay',link[1]);h['retestedIn']='overlay-replay'
            prior=h.get('priorImage')
            if prior:
                name='before-'+prior['archive'].replace('/','-')
                for old in (AUDIT/prior['archive'],THIS/'evidence/images'/name.replace('#','-')):
                    if old.is_file() and sha(old)==prior['sha256']:
                        h['image']=picture(old,target,name)
                        break
            if link in lookup:
                r=lookup[link]
                r['history']=h
                if h['title']=='微观演示提示':
                    require('微观示意' in str(r['actual']) or r['conclusion']=='失败','需重查微观提示 '+r['id'])
                h['retested']=r['conclusion']
            elif not interim:raise ValueError('旧项没有复验 '+str(link))
        pack.writestr('history.json',write_json(history))
    summary=dict(version=version or {},interim=interim,missing=missing,suites=list(data),history=len(history),
      retested=sum('retested'in h for h in history),created=datetime.datetime.now(datetime.timezone.utc).isoformat(),
      supplements=supplements,
      counts={kind:dict(collections.Counter(r['conclusion']for r in records if r['type']==kind))for kind in ('项目','基准','附加反例','模拟性能','现场')},
      severity={z:dict(collections.Counter(r['conclusion']for r in records if r['severity']==z and r['type']=='项目'))for z in ('P0','P1','P2')},
      inventory=data.get('books',{}).get('inventory',{}),archiveSha256=sha(archive),
      status='未取得真实希沃设备的现场证据，无法确认课堂可交付。')
    dump(target/'summary.json',summary)
    packdata=dict(summary=summary,titles=TITLES,metadata=metadata,records=records)
    text=write_json(packdata).replace('\u2028','\\u2028').replace('\u2029','\\u2029')
    (target/'records.js').write_text('window.recordsArchive='+text+';\n',encoding='utf-8')
    shutil.copyfile(THIS/'viewer.html',target/'index.html')
    shutil.copyfile(THIS/'SEEWOCHECK.md',target/'SEEWOCHECK.md')
    (target/'SHA256SUMS.txt').write_text(''.join(sha(f)+'  '+f.relative_to(target).as_posix()+'\n'
          for f in sorted(target.rglob('*'))if f.is_file() and f.name!='SHA256SUMS.txt'))
    print('reports',len(data),'records',len(records),summary['counts'],'retested',summary['retested'],'of',summary['history'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',type=Path,default=AUDIT/'current')
    p.add_argument('--dest',type=Path,default=AUDIT/'publish')
    p.add_argument('--interim',action='store_true',help='允许缺套件，仅供明确标记的中间版。')
    p.add_argument('--mesh-supplement',type=Path,help='另列中间版之后的网格补验，不合并统计。')
    p.add_argument('--later-run',type=Path,nargs=3,help='三组后续冰 Ih、来源和单位的补验记录，作为单独的附件。')
    p.add_argument('--report',type=Path,help='同构建说明文档。')
    p.add_argument('--include-previous',action='store_true',help='附上原始 4b5639af 的错页、批注、逐帧日志与对应脚本，不合并旧版成绩。')
    p.add_argument('--native-review',type=Path,nargs=2,help='后续本机服务结果目录及所用完整冻结清单。仅允许可执行文件变更。')
    o=p.parse_args();target=o.dest.resolve()
    if target.parent!=AUDIT or not target.name.startswith('publish'):raise ValueError('输出限 work/seewo-audit/publish*')
    if target.exists():raise FileExistsError('请先保存前次核验结果，并使用新目录 '+str(target))
    with tempfile.TemporaryDirectory(dir=AUDIT,prefix='archive-')as tmp:
        folder=Path(tmp)/'evidence';folder.mkdir()
        build(o.run.resolve(),folder,o.interim,o.mesh_supplement,o.report,o.later_run,o.include_previous,o.native_review)
        folder.rename(target)
    print(target)
