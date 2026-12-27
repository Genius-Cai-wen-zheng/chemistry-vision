"""Compile the reviewed organic lessons. Run from the project root.

python tools/organic_routes.py            # write only src/organic-data.json
python tools/organic_routes.py --check    # validate data and byte-for-byte output
python tools/organic_routes.py --report   # print the route list and page anchors

The text file uses one-based book and print page numbers, e.g. 549, 2110.
A term is [coefficient*]modelID[:mark]. Salt, metal and polymer formulae are
explicitly separate from molecules. All coefficients are supplied by the lesson
writer. Each atom count, including H, is checked against actual model atoms.
Polynomial arithmetic checks coefficients of n and constants independently.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

SOURCE = Path('tools/organic_routes.txt')
OUT = Path('src/organic-data.json')
BOOKS = json.loads(Path('src/books.json').read_text())
MODELS = {m['id']: m for m in json.loads(Path('src/models.json').read_text())}
SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
ORDER = 'C H O N S F Cl Br I Na K Ag Cu Mn Cr Zn Ca Si'.split()
# Labels disambiguate constitution when the model's compact formula is absent.
LABELS = dict(
    furandioic='HOOC(C4H2O)COOH', tegdA='CH2=CHCOO(CH2CH2O)3COCH=CH2', pBenzenediamine='对-H2NC6H4NH2',
    C2H4='CH2=CH2', C2H2='HC≡CH', C2H6='CH3CH3', C3H8='CH3CH2CH3',
    oleic='顺-CH3(CH2)7CH=CH(CH2)7COOH', C2H5Cl='CH3CH2Cl', CCl3H='CHCl3', C6H12='环-C6H12',
    methylcyclohexane='C6H11CH3', oNitrotoluene='邻-CH3C6H4NO2',
    pNitrotoluene='对-CH3C6H4NO2', nitrobenzene='C6H5NO2',
    glucoseLin='C6H12O6（葡萄糖）', glucoseA='C6H12O6（α 环式）',
    glucoseB='C6H12O6（β 环式）', fructoseLin='C6H12O6（果糖）',
    sucrose='C12H22O11（蔗糖）', alphamaltose='C12H22O11（麦芽糖）',
    tribromoPhenol='C6H2Br3OH', aspirin='邻-CH3COOC6H4COOH',
    salicylic='邻-HOC6H4COOH', terephthalic='对-HOOCC6H4COOH',
    ethyleneoxide='C2H4O（环氧乙烷）', coumarin='C9H6O2（香豆素）',
    oCoumaricZ='顺-邻-HOC6H4CH=CHCOOH', oCoumaricE='反-邻-HOC6H4CH=CHCOOH',
    oCoumaraldehydeZ='顺-邻-HOC6H4CH=CHCHO',
    methylcyanoacrylate='CH2=C(CN)COOCH3', ethylcyanoacrylate='CH2=C(CN)COOC2H5',
    butylcyanoacrylate='CH2=C(CN)COOC4H9', octylcyanoacrylate='CH2=C(CN)COOC8H17',
    glyala='H2NCH2CONHCH(CH3)COOH', alagly='H2NCH(CH3)CONHCH2COOH',
    alanineDipep='H2NCH(CH3)CONHCH(CH3)COOH', glutathione='C10H17N3O6S',
    dimethylTerephthalate='对-C6H4(COOCH3)2', BHET='对-C6H4(COOCH2CH2OH)2',
    methylmethacrylate='CH2=C(CH3)COOCH3', tetrafluoroethylene='CF2=CF2',
    alphaChloropropanoicS='CH3CHClCOOH', chloroDiene='CH2=CClCH=CH2',
    acrylic='CH2=CHCOOH', acrylonitrile='CH2=CHCN',
    pHydroxybenzaldehyde='对-HOC6H4CHO', oHydroxybenzaldehyde='邻-HOC6H4CHO',
    trans2butene='反-CH3CH=CHCH3', benzylalcohol='C6H5CH2OH', vinylOH='CH2=CHOH',
    acetoneCyanohydrin='(CH3)2C(OH)CN', methylbenzoate='C6H5COOCH3',
    acrolein='CH2=CHCHO', crotonaldehydeE='CH3CH=CHCHO', styrene='C6H5CH=CH2',
    triethyleneglycol='HO(CH2CH2O)3H', diethyleneGlycol='HO(CH2CH2O)2H',
    mesoDibromobutane='CH3CHBrCHBrCH3', divinylBenzeneP='对-C6H4(CH=CH2)2',
    chloroacetic='ClCH2COOH', butylchloroacetate='ClCH2COOC4H9',
    butylcyanoacetate='NCCH2COOC4H9', chloropropanoic='ClCH2CH2COOH',
    propylacetate='CH3COOCH2CH2CH3', vinylAcetate='CH3COOCH=CH2',
    buteneDiolE='反-HOCH2CH=CHCH2OH', butenediClE='反-ClCH2CH=CHCH2Cl',
    buteneDiolZ='顺-HOCH2CH=CHCH2OH', butenediClZ='顺-ClCH2CH=CHCH2Cl',
    aniline='C6H5NH2', ethyleneCarbonate='C3H4O3（碳酸乙烯酯）',
)
# Formula-only entities. Names are not IDs of, or links to, isolated molecules.
# key: (name, elemental formula, displayed formula, [ionic charge])
FORMULAS = {
    'butanenitrile': ('丁腈', 'C4H7N', 'CH3CH2CH2CN'),
    'prOEt': ('1-乙氧基丙烷', 'C5H12O', 'CH3CH2CH2OCH2CH3'),
    'NaCN': ('氰化钠', 'NaCN', 'NaCN'),
    'propionitrile': ('丙腈', 'C3H5N', 'CH3CH2CN'),
    'dibromopropene': ('1,2-二溴-1-丙烯', 'C3H4Br2', 'CH3CBr=CHBr'),
    'dibromo12': ('3,4-二溴-1-丁烯', 'C4H6Br2', 'CH2=CHCHBrCH2Br'),
    'dibromo14': ('1,4-二溴-2-丁烯', 'C4H6Br2', 'BrCH2CH=CHCH2Br'),
    'cyanoAdduct': ('2-氰基-3-羟基丙酸正丁酯', 'C8H13NO3', 'HOCH2CH(CN)COOC4H9'),
    'coumarAdduct': ('3-羟基-3-(2-羟基苯基)丙醛', 'C9H10O3', '邻-HOC6H4CH(OH)CH2CHO'),
    'Zn': ('锌', 'Zn', 'Zn'), 'ZnOAc': ('乙酸锌', 'C4H6O4Zn', '(CH3COO)2Zn'),
    'CaCO3': ('碳酸钙', 'CaCO3', 'CaCO3'), 'CaOAc': ('乙酸钙', 'C4H6O4Ca', '(CH3COO)2Ca'),
    'Na': ('钠', 'Na', 'Na'), 'NaOH': ('氢氧化钠', 'NaOH', 'NaOH'),
    'KOH': ('氢氧化钾', 'KOH', 'KOH'), 'NaCl': ('氯化钠', 'NaCl', 'NaCl'),
    'NaBr': ('溴化钠', 'NaBr', 'NaBr'), 'NaI': ('碘化钠', 'NaI', 'NaI'),
    'KBr': ('溴化钾', 'KBr', 'KBr'), 'KCl': ('氯化钾', 'KCl', 'KCl'),
    'NaHCO3': ('碳酸氢钠', 'NaHCO3', 'NaHCO3'),
    'Na2CO3': ('碳酸钠', 'Na2CO3', 'Na2CO3'),
    'NaOEt': ('乙醇钠', 'C2H5ONa', 'CH3CH2ONa'),
    'NaOPr': ('1-丙醇钠', 'C3H7ONa', 'CH3CH2CH2ONa'),
    'NaOPh': ('苯酚钠', 'C6H5ONa', 'C6H5ONa'),
    'NaOAc': ('乙酸钠', 'C2H3O2Na', 'CH3COONa'),
    'NaOFor': ('甲酸钠', 'CHO2Na', 'HCOONa'),
    'NaOBz': ('苯甲酸钠', 'C7H5O2Na', 'C6H5COONa'),
    'NaSt': ('硬脂酸钠', 'C18H35O2Na', 'C17H35COONa'),
    'NaAcr': ('丙烯酸钠', 'C3H3O2Na', 'CH2=CHCOONa'),
    'NH4Cl': ('氯化铵', 'NH4Cl', 'NH4Cl'),
    'anilinium': ('盐酸苯胺', 'C6H8ClN', '[C6H5NH3]Cl'),
    'GlyPlus': ('甘氨酸阳离子', 'C2H6NO2', '⁺H3NCH2COOH', 1),
    'GlyMinus': ('甘氨酸阴离子', 'C2H4NO2', 'H2NCH2COO⁻', -1),
    'NH4OAc': ('乙酸铵', 'C2H7O2N', 'CH3COONH4'),
    'Ag': ('银', 'Ag', 'Ag'), 'Cu': ('铜', 'Cu', 'Cu'),
    'CuO': ('氧化铜', 'CuO', 'CuO'), 'Cu2O': ('氧化亚铜', 'Cu2O', 'Cu2O'),
    'CuOH2': ('氢氧化铜', 'CuO2H2', 'Cu(OH)2'),
    'AgNH3': ('银氨溶液中的反应试剂', 'AgN2H7O', '[Ag(NH3)2]OH'),
    'CaCl2': ('氯化钙', 'CaCl2', 'CaCl2'), 'CaC2': ('碳化钙', 'CaC2', 'CaC2'), 'CaOH2': ('氢氧化钙', 'CaO2H2', 'Ca(OH)2'),
    'Cr2O7': ('重铬酸根离子', 'Cr2O7', 'Cr2O7²⁻', -2),
    'CrIII': ('铬离子', 'Cr', 'Cr³⁺', 3),
    'PhOm': ('苯酚根离子', 'C6H5O', 'C6H5O⁻', -1),
    'AcOm': ('乙酸根离子', 'C2H3O2', 'CH3COO⁻', -1),
    'MnO4': ('高锰酸根离子', 'MnO4', 'MnO4⁻', -1),
    'MnII': ('锰离子', 'Mn', 'Mn²⁺', 2), 'Hp': ('氢离子', 'H', 'H⁺', 1),
    'OHm': ('氢氧根离子', 'OH', 'OH⁻', -1),
    'HCO3m': ('碳酸氢根离子', 'HCO3', 'HCO3⁻', -1),
    'Stearin': ('三硬脂酸甘油酯', 'C57H110O6', '(C17H35COO)3C3H5'),
    'Olein': ('三油酸甘油酯', 'C57H104O6', '(C17H33COO)3C3H5'),
    'NH4Gluconate': ('葡萄糖酸铵', 'C6H15NO7', 'CH2OH(CHOH)4COONH4'),
    'NaGluconate': ('葡萄糖酸钠', 'C6H11NaO7', 'CH2OH(CHOH)4COONa'),
    'NH3Gly': ('甘氨酸盐酸盐', 'C2H6ClNO2', '[H3NCH2COOH]Cl'),
    'NaGly': ('甘氨酸钠', 'C2H4NNaO2', 'H2NCH2COONa'),
    'GlyIon': ('甘氨酸内盐', 'C2H5NO2', '⁺H3NCH2COO⁻'),
    'AlaIon': ('丙氨酸内盐', 'C3H7NO2', '⁺H3NCH(CH3)COO⁻'),
    'NaAla': ('丙氨酸钠', 'C3H6NNaO2', 'CH3CH(NH2)COONa'),
    'NH3Ala': ('丙氨酸盐酸盐', 'C3H8ClNO2', '[CH3CH(NH3)COOH]Cl'),
}
# Each polymer is counted as n repeat units plus explicit terminal atoms (if
# present). No arbitrary oligomer geometry and no extrapolated polymer model.
POLYMERS = {
    'PPhLA': ('芳香族取代的聚酯', 'C9H8O2', 'H[—OCH(C6H5)CH2CO—]ₙOH', 'H2O'),
    'PPTA': ('聚对苯二甲酰对苯二胺', 'C14H10N2O2', 'HO[—COC6H4CONHC6H4NH—]ₙH', 'H2O'),
    'PEF': ('聚呋喃二甲酸乙二醇酯', 'C8H6O5', 'H[—OCH2CH2OCO(C4H2O)CO—]ₙOH', 'H2O'),
    'PF': ('线型酚醛树脂', 'C7H6O', 'H[—C6H3(OH)CH2—]ₙOH', 'H2O'),
    'SAN': ('苯乙烯与丙烯腈交替共聚物', 'C11H11N', '[—CH2—CH(C6H5)—CH2—CH(CN)—]ₙ'),
    'ABS': ('三单体共聚物示例', 'C15H17N', '[—CH2—CH(CN)—CH2—CH=CH—CH2—CH2—CH(C6H5)—]ₙ'),
    'PSS': ('聚苯乙烯磺酸', 'C8H8O3S', '[—CH2—CH(C6H4SO3H)—]ₙ'),
    'PE': ('聚乙烯', 'C2H4', '[—CH2—CH2—]ₙ'),
    'PP': ('聚丙烯', 'C3H6', '[—CH2—CH(CH3)—]ₙ'),
    'PS': ('聚苯乙烯', 'C8H8', '[—CH2—CH(C6H5)—]ₙ'),
    'PVC': ('聚氯乙烯', 'C2H3Cl', '[—CH2—CHCl—]ₙ'),
    'PTFE': ('聚四氟乙烯', 'C2F4', '[—CF2—CF2—]ₙ'),
    'PAN': ('聚丙烯腈', 'C3H3N', '[—CH2—CH(CN)—]ₙ'),
    'PVAc': ('聚乙酸乙烯酯', 'C4H6O2', '[—CH2—CH(OCOCH3)—]ₙ'),
    'PVA': ('聚乙烯醇', 'C2H4O', '[—CH2—CH(OH)—]ₙ'),
    'PAc': ('聚乙炔', 'C2H2', '[—CH=CH—]ₙ'),
    'PMMA': ('聚甲基丙烯酸甲酯', 'C5H8O2', '[—CH2—C(CH3)(COOCH3)—]ₙ'),
    'PAANa': ('聚丙烯酸钠', 'C3H3O2Na', '[—CH2—CH(COONa)—]ₙ'),
    'PAA': ('聚丙烯酸', 'C3H4O2', '[—CH2—CH(COOH)—]ₙ'),
    'PECA': ('聚α-氰基丙烯酸乙酯', 'C6H7NO2', '[—CH2—C(CN)(COOC2H5)—]ₙ'),
    'PBCA': ('聚α-氰基丙烯酸丁酯', 'C8H11NO2', '[—CH2—C(CN)(COOC4H9)—]ₙ'),
    'PB': ('聚1,3-丁二烯', 'C4H6', '[—CH2—CH=CH—CH2—]ₙ'),
    'PI': ('聚异戊二烯', 'C5H8', '[—CH2—C(CH3)=CH—CH2—]ₙ'),
    'PCP': ('聚氯丁二烯', 'C4H5Cl', '[—CH2—CCl=CH—CH2—]ₙ'),
    'starch': ('淀粉', 'C6H10O5', '(C6H10O5)ₙ'),
    'cellulose': ('纤维素', 'C6H10O5', '(C6H10O5)ₙ'),
    'PA66': ('聚酰胺 66', 'C12H22N2O2', 'H[—NH(CH2)6NHCO(CH2)4CO—]ₙOH', 'H2O'),
    'PA6': ('聚酰胺 6', 'C6H11NO', 'H[—NH(CH2)5CO—]ₙOH', 'H2O'),
    'PET': ('聚对苯二甲酸乙二醇酯', 'C10H8O4', 'H[—OCH2CH2OCOC6H4CO—]ₙOH', 'H2O'),
    'PETbisOH': ('双羟基封端的聚酯', 'C10H8O4', 'H[—OCH2CH2OCOC6H4CO—]ₙOCH2CH2OH', 'C2H6O2'),
    'PLA': ('聚乳酸', 'C3H4O2', 'H[—OCH(CH3)CO—]ₙOH', 'H2O'),
    'PGAla': ('聚丙氨酸', 'C3H5NO', 'H[—NHCH(CH3)CO—]ₙOH', 'H2O'),
}

def parse_formula(s):
    pieces = re.findall(r'([A-Z][a-z]?)(\d*)', s)
    assert ''.join(a + n for a, n in pieces) == s, s
    c = Counter()
    for a, n in pieces:
        assert a in ORDER, (s,a)
        c[a] += int(n or 1)
    return c

def lin(a, b, parens=False):
    """Return a*n+b as a classroom label."""
    if not a:
        return str(b).replace('-', '−')
    t = ('n' if a == 1 else str(a)+'n') + (f'{b:+}'.replace('-', '−') if b else '')
    return '('+t+')' if parens and b else t

def parse_coeff(s):
    if s.isdigit():
        a,b = 0,int(s)
    else:
        m = re.fullmatch(r'(\d*)n([+-]\d+)?',s)
        assert m, s
        a,b = int(m[1] or 1),int(m[2] or 0)
    assert a >= 0 and 2*a+b > 0
    return a,b

def reaction_site(m,key):
    """Locate a route-specific site on the unchanged model's bonding graph."""
    elem = [a[0] for a in m['atoms']]
    graph = [{} for _ in elem]
    for i,j,order in m['bonds']:
        graph[i][j] = graph[j][i] = order
    def near(s,element):
        return {j for i in s for j in graph[i] if elem[j]==element}
    carbons = {i for i,e in enumerate(elem) if e=='C'}
    if key=='甲基':
        assert m['id'] in ('C3H6','toluene')
        site = {i for i in carbons if len(near([i],'H'))==3}
        assert len(site)==1 and len(near(site,'C'))==1
    elif key=='乙基':
        assert m['id']=='ethylbenzene'
        site = carbons-set(focus(m,'苯环'))
        assert len(site)==2 and len(near(site,'H'))==5 and len(near(site,'C'))==3
    elif key=='六元碳环':
        assert m['id']=='methylcyclohexane'
        ring = {i for i in carbons if len(near([i],'C'))>=2}
        assert len(ring)==6 and all(len(near([i],'C')&ring)==2 for i in ring)
        assert all(order==1 for *_,order in m['bonds'])
        return sorted(ring)
    elif key=='α-碳与α-氢':
        assert m['id'] in ('propanoic','CH3COOH')
        carboxyl = set(focus(m,'羧基')) & carbons
        site = near(carboxyl,'C')
        assert len(carboxyl)==len(site)==1 and len(near(site,'H')) in (2,3)
    elif key=='活泼亚甲基':
        assert m['id']=='butylcyanoacetate'
        ester,nitrile = (set(focus(m,mark))&carbons for mark in ('酯基','氰基'))
        site = near(ester,'C') & near(nitrile,'C')
        assert len(site)==1 and len(near(site,'H'))==2
    else:
        assert m['id']=='C6H5OH' and key in ('邻位碳氢键','邻、对位碳氢键')
        ipso = near(focus(m,'酚羟基'),'C')
        ortho = near(ipso,'C')
        para = carbons-ortho-near(ortho,'C')
        assert len(ipso)==len(para)==1 and len(ortho)==2
        site = ortho if key=='邻位碳氢键' else ortho|para
        assert len(near(site,'H'))==len(site)
    return sorted(site|near(site,'H'))

def focus(m, key):
    if not key: return []
    if key in ('碳骨架','碳碳单键','碳原子','氧原子','羰基氧','氯原子','溴原子','氢原子'):
        element = {'氧原子':'O','羰基氧':'O','氯原子':'Cl','溴原子':'Br','氢原子':'H'}.get(key,'C')
        atoms = [i for i, row in enumerate(m['atoms']) if row[0] == element]
        if key=='碳碳单键':
            assert len(atoms)==2 and any(sorted([a,b])==atoms and order==1 for a,b,order in m['bonds'])
        if key=='羰基氧':
            assert len(atoms)==1 and any(atoms[0] in (a,b) and order==2 for a,b,order in m['bonds'])
    elif key in ('甲基','乙基','六元碳环','α-碳与α-氢','活泼亚甲基','邻位碳氢键','邻、对位碳氢键'):
        atoms = reaction_site(m,key)
    else:
        atoms = next((z['atoms'] for z in m.get('marks',[]) if z['name']==key),[])
    assert atoms and len(set(atoms))==len(atoms) and 0<=min(atoms)<=max(atoms)<len(m['atoms']), (m['id'],key)
    return atoms

def parse_side(text):
    counts, terms = {}, []
    for term in text.split():
        co, _, token = term.rpartition('*')
        phase = token[-1] if token[-1] in '↑↓' else ''
        k, _, mark = token.removesuffix(phase).partition(':')
        a,b = parse_coeff(co or '1')
        m = MODELS.get(k)
        charge = 0
        per = {}
        if k in POLYMERS:
            assert not m and not mark and (a,b)==(0,1)
            name,unit,label,*ends = POLYMERS[k]
            formula = '(' + unit + ')n' + ('+' + ends[0] if ends else '')
            kind = '链节与端基' if ends else ('组成通式' if k in ('cellulose','starch') else '链节式')
            per = parse_formula(unit)
            fixed = parse_formula(ends[0] if ends else '')
        elif k in FORMULAS:
            assert not m and not mark
            name, formula, label, *ions = FORMULAS[k]
            charge = ions[0] if ions else 0
            kind = '离子式' if charge else ('结构简式' if k in ('Olein','Stearin','GlyIon','AlaIon','dibromopropene','dibromo12','dibromo14','butanenitrile','prOEt','propionitrile','cyanoAdduct','coumarAdduct') else '化学式')
            fixed = parse_formula(formula)
        else:
            assert m, k
            name,formula = m['name'],m['formula']
            kind = '三维分子'
            label = LABELS.get(k) or m.get('condensed') or formula
            fixed = Counter(x[0] for x in m['atoms'])
            assert fixed == parse_formula(formula), (k,formula,fixed)
            assert m.get('source') and m.get('url') and (not m.get('pose') or len(m['pose'])==4)
        if charge: fixed['电荷'] = charge
        for element in set(per)|set(fixed):
            c,d = per.get(element,0),fixed.get(element,0)
            assert a*c==0
            left, right = counts.get(element, (0,0))
            counts[element] = left+a*d+b*c, right+b*d
        datum = dict(key=k, name=name, kind=kind, label=label.translate(SUB), formula=formula, coeff=lin(a,b,True))
        if phase: datum['phase'] = phase
        if m:
            datum['id'] = k
            if mark:
                datum.update(mark=mark, focus=focus(m,mark))
        terms.append(datum)
    return counts, terms

def page(code):
    assert re.fullmatch(r'[25][1-9][0-9]{0,2}',code),code
    i,p = int(code[0])-1,int(code[1:])
    assert p<BOOKS['books'][i]['appendix']
    return [i,p]

def compile_row(line):
    sec,name,typ,anchors,expr,cond,prompt,point,limit,keywords = line.split('|')
    assert all(x and x==x.strip() for x in (sec,name,typ,anchors,expr,cond,prompt,point,limit)),line
    assert not any(c in line for c in '<>&\t')
    refs = [page(k) for k in anchors.split()]
    related = [x['id'] for x in BOOKS['lessons'] if any(x['book']==b and x['start']<=p<=x['end'] for b,p in refs)]
    lhs, arrow, rhs = re.split(' ([=⇌]) ',expr)
    left, lt = parse_side(lhs)
    right, rt = parse_side(rhs)
    assert lt and rt and (any(t.get('id') for t in lt+rt) or lt[0]['key'] in ('GlyIon','PS')),expr
    for element in set(left)|set(right):
        assert left.get(element,(0,0))==right.get(element,(0,0)),(element,left,right)
    order = ORDER + ['电荷']
    assert set(left)<=set(order)
    rows = [[el,lin(*left.get(el,(0,0)))] for el in order if el in left or el in right]
    def side(terms,raw=False):
        if raw:
            return ' + '.join(t.get('id') if t.get('id') in ('CH3CH2OH','CH3CHO','CH3COOH','CH3COOCH2CH3') else t['formula'] for t in terms)
        return ' + '.join(('' if t['coeff']=='1' else t['coeff'])+t['label']+t.get('phase','') for t in terms)
    raw = side(lt,True)+' '+arrow+' '+side(rt,True)
    arrow = '→' if arrow=='=' else arrow
    eq = side(lt)+' '+arrow+' '+side(rt)
    scope = '微观示意 · 分步表征，不代表实际机理或时间尺度。'
    if any(t['key'] in ('PSS','PS','ABS','SAN') or any(m['name']=='苯环' for m in MODELS.get(t['key'],{}).get('marks',[])) for t in lt+rt):
        scope += '苯环的凯库勒式只是一种表示方法，双键不会实际轮换。'
    data = dict(scope=scope,section=sec,refs=refs,related=related,prompt=prompt,limit=limit,keywords=keywords.split(),
                species=lt+rt,cut=len(lt),rows=rows,arrow=arrow,equation=eq)
    return [name,raw,typ,cond,point,refs[0],data]

# Stable links used in prepared materials and old class favourites.
ORIGINAL = ('乙烯水合','乙醇消去','乙醇氧化','乙醛还原','乙醛氧化','乙酸酯化','酯的水解','烯烃加氢','氯化氢加成','甲烷取代','甲烷燃烧','乙醇燃烧')

def compile_all():
    rows = []
    for no,line in enumerate(SOURCE.read_text().splitlines(),1):
        if not line.strip() or line.startswith('#'): continue
        try: rows.append(compile_row(line))
        except Exception as e:
            raise ValueError(f'{SOURCE}:{no} {line[:70]}') from e
    assert tuple(r[0] for r in rows[:12])==ORIGINAL
    assert len(set(r[0] for r in rows))==len(rows)
    return rows

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    p.add_argument('--report', action='store_true')
    p.add_argument('--out', type=Path, default=OUT)
    args = p.parse_args()
    routes = compile_all()
    js = json.dumps(routes,ensure_ascii=False,separators=(',',':'))+'\n'
    if args.check:
        assert js==args.out.read_text(), f'Outdated data: {args.out}'
    elif not args.report:
        args.out.write_text(js)
    if args.report:
        for i,(name,_,_,_,_,_,data) in enumerate(routes):
            print(f'{i:3}',name,','.join(f'{b+1}/{p}' for b,p in data['refs']),data['equation'])
    print(f'{len(routes)} balanced routes, {len({t["id"] for r in routes for t in r[6]["species"] if "id" in t})} verified molecular models')
    print(dict(Counter(r[6]['section'] for r in routes)))

if __name__=='__main__':
    main()
