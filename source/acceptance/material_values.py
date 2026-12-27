"""Independent numerical checks of displayed phase, spectrum, and composition data."""
from xml.etree import ElementTree as ET
from pathlib import Path
from fractions import Fraction
from importlib.metadata import version
from iapws import IAPWS95
from iapws._iapws import _Ice
from evidence import DIST,THIS,read,sha,cmdline,Evidence
from checks import require,formula

ROOT=DIST/'data';MEDIA=ROOT/'media';REF=THIS/'phases.json'
def compact(t):return ''.join(t.split())
def run(o):
    lib=read(ROOT/'library.json');basics=read(REF)
    catalog={a['id'].split('/')[-1]:a for a in lib['assets'] if a['kind']=='extra'}
    pages={v['id']:v for v in lib['pages']}
    e=Evidence('material-values',o.out,[REF,ROOT/'library.json',DIST/'books'/lib['books'][3]['asset'],DIST/'books'/lib['books'][4]['asset']])
    e.data.update(scope='真实 SVG、步骤 JSON 与鲁科版教材原页核对。物态采用 NIST Chemistry WebBook 的纯物质常压相变温度。冰、水计算使用 IAPWS 物性方程。谱图按原书简化读数，不做实验峰形拟合。',iapws=version('iapws'))
    def test(slug,n,src,aim,check):
        a=catalog[slug];stem=a['key']+f'.s{n:02}'
        f=MEDIA/(stem+'.svg');w=MEDIA/(a['key']+'.steps.json')
        p=pages[src];page=DIST/'pages'/str(p['book'])/(str(p['pdf'])+'.webp')
        v=dict(source=src,paper=p['paper'],pdf=p['pdf'],imageSha256=sha(page),svg=f.name)
        try:
            t=read(w)[n-1];labels=[''.join(el.itertext())for el in ET.parse(f).findall('.//{*}text')]
            v.update(svgSha256=sha(f),stateSha256=sha(w),labels=labels,row=t)
            require(src==t['source'] and t['title']==labels[0],'引用或标题不符')
            check(v,t,list(map(compact,labels)))
            ok=True
        except Exception as exc:ok=False;v['error']=str(exc)
        e.record(a['id']+'/'+str(n),aim,v,ok,'P0',
                 '核对 '+src+'，打开 #'+a['id']+' 第 '+str(n)+' 步及单张导出 data/media/'+f.name+'，按记录中的数据复算。')
    def values(d,t,L):
        # Corresponding IAPWS reference formulations, normal atmospheric pressure.
        p=.101325
        ice=_Ice(273.15,p)
        waters=[IAPWS95(T=273.15+c,P=p)for c in range(0,9,2)]
        heat=(waters[0].h-ice['h'])*.018015268
        d.update(pressure_MPa=p,temperature_C=list(range(0,9,2)),ice_kg_m3=ice['rho'],water_kg_m3=[w.rho for w in waters],fusion_kJ_mol=heat,
          sourceEquations=['https://iapws.org/relguide/IAPWS95-2018.html','https://iapws.org/relguide/Ice-Rev2009.html'])
        if '5.0'in t['caption']:
            d['bookEstimate']=5/(2*18.8)
            require(round(heat,2)==6.01 and round(d['bookEstimate']*100)==13 and
                all(any(q in x for x in L)for q in ('5.0÷(2×18.8)≈13%','6.01kJ/mol','不能测得氢键断裂比例')),'教材假定或物性范围错误')
        elif '约 4'in t['caption']:
            require(all(str(round(w.rho,3))in L for w in waters)and max(waters,key=lambda w:w.rho) is waters[2]and 'IAPWS-95'in L,'水密度曲线或温度取样错误')
        else:
            d['sameMassVolumeRatio']=waters[0].rho/ice['rho']
            require(round(waters[0].rho,1)>round(ice['rho'],1) and str(round(waters[0].rho,1))in L and str(round(ice['rho'],1))in L,'密度或比较结论不符')
    for n,aim in [(2,'0 ℃ 附近等质量冰体积较大。'),(3,'常压液态水在每隔 2 ℃ 的采样点中以 4 ℃ 密度最大。'),(4,'区分原书熔化热和 IAPWS 的焓差，注明破坏氢键的比例仅为教材简化估算。')]:
        test('x4-icevolume',n,'B4-P77',aim,values)
    def phase(cas,v):
        r=basics[cas];m=r['fus'][0];b=r.get('boil',[None])[0]
        entry=dict(melting=m,boiling=b,name=r['name'],url=r['source'],referenceSha256=r['rawSha256'])
        if 298.15<m['kelvin']-(m['uncertainty'] or 0):state='固体'
        else:
            require(298.15>m['kelvin']+(m['uncertainty'] or 0) and b,'25 ℃ 相态未定')
            state='气体' if 298.15>b['kelvin']+(b['uncertainty'] or 0) else '液体'
            require(abs(298.15-b['kelvin'])>(b['uncertainty']or 0),'温度贴近相变点')
        entry['at25C']=state;v.setdefault('nist',{})[cas]=entry
        return state
    def wax(v,t,L):
        require('25 ℃'in t['caption']and '常压'in t['caption'],'未限定温压')
        for N,cas,F in [(4,'106978','C₄H₁₀'),(11,'1120214','C₁₁H₂₄'),(13,'629505','C₁₃H₂₈'),(27,'593497','C₂₇H₅₆'),(29,'630035','C₂₉H₆₀')]:
            atoms,q=formula(F)
            require(q==0 and atoms=={'C':N,'H':2*N+2} and L[L.index(F)+1]==phase(cas,v),'正构烷烃组成或相态不符 '+F)
    test('x5-waxchains',2,'B5-P25','25 ℃、常压，五个纯正构烷烃化学式和物态均与 NIST 物性相符。',wax)
    def organic(v,t,L):
        if '5.5℃'in L:
            require(phase('71432',v)=='液体','苯在 25 ℃ 应为液态')
            r=basics['71432']
            require(round(r['fus'][0]['kelvin']-273.15,1)==5.5 and round(r['boil'][0]['kelvin']-273.15)==80 and '80℃'in L and '25℃'in L,'苯相变点或温度标记错误')
        elif 'PX'in t['caption']:
            require(phase('106423',v)=='液体'and 'C₈H₁₀'in L and '混溶'in t['caption'],'对二甲苯的物态和组成不符')
        else:
            require(phase('106945',v)=='液体'and round(basics['106945']['boil'][0]['kelvin']-273.15)==71 and '常压沸点约71℃'in L,'1-溴丙烷的相变点不符')
    test('x5-arenephases',1,'B5-P33','按课本取值，纯苯常压熔点约 5.5 ℃，沸点约 80 ℃。',organic)
    test('x5-arenephases',4,'B5-P33','对二甲苯在常温常压下为液体，核对结构式和乙醚混溶语境。',organic)
    test('x5-makepropyl',2,'B5-P54','常压下 1-溴丙烷沸点约 71 ℃。',organic)
    def quantity(v,t,L):
        nC=Fraction('70.4')/44;nH=2*Fraction('19.8')/18;nN=2*Fraction('2.24')/Fraction('22.4')
        nO=(Fraction('30.6')-nC*12-nH-nN*14)/16
        ns=[nC,nH,nN,nO];ratios=[q/min(ns)for q in ns];v.update(moles=list(map(float,ns)),stoichiometry=list(map(float,ratios)),input='30.6 g 样品。70.4 g CO₂，19.8 g H₂O，标准状况下 2.24 L N₂。教材采用 22.4 L/mol。')
        require(ratios==[8,11,1,2]and all(x+str(float(q))+'mol'in L for x,q in zip('CHNO',ns)),'物质的量与燃烧数据不符')
    test('x5-measurements',2,'B5-P133','由原页燃烧数据和总质量独立求最简式。',quantity)
    def mass(v,t,L):
        masses=[12*n+(2*n+1)for n in range(1,5)]+[5*12+12];M=12*8+11+14+16*2;v.update(pentane_m_z=masses,otherSample_Mr=M)
        require(all(str(m)in L for m in masses)and 'C₈H₁₁NO₂'in L and M==153 and '153÷153=1'in L and '两个样品不能混用'in t['caption'],'质谱标注和样品对应错误')
    test('x5-measurements',4,'B5-P134','对照图 3-2-5 的五个 m/z 与第 133 页给定的医用胶相对分子质量，分别核算。',mass)
    def ir(v,t,L):
        pairs=[('C≡N','2237'),('酯中C=O','1732'),('C=C','1616'),('C—O—C','1188')]
        v.update(expectedPairs=pairs)
        require(all(L[L.index(key)+1]==num for key,num in pairs)and '不模拟吸收强度'in t['caption'],'谱峰位置、顺序或标注语义错误')
    test('x5-measurements',5,'B5-P135','按教材图 3-2-6 查四处红外波数及对应基团。',ir)
    def hydrogen(v,t,L):
        values=[1,1,2,1,6]if t['source']=='B5-P135'else[1,1,2,3,3]
        v['textbookIntegration']=values
        require([int(x)for x in L if x.isdigit()][:5]==values and sum(values)==(11 if values[-1]==6 else 10),'教材氢谱简化积分比例或氢总数不符')
        if values[-1]==3:require(any('3363cm⁻¹'in x for x in L)and '简化分组'in t['caption'],'2-丁醇羟基峰标注或氢谱适用范围错误')
        else:require('异丁酯'in t['caption']and any('CH₂CH(CH₃)₂'in x for x in L),'误用正丁基而非异丁基')
    test('x5-measurements',6,'B5-P135','教材图 3-2-7 的异丁酯氢谱积分合计 11。',hydrogen)
    test('x5-butanolmap',2,'B5-P41','按教材简化分组核对 2-丁醇的红外与氢谱。',hydrogen)
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
