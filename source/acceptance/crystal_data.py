"""Regenerate one reference unit cell per COD deposition with Gemmi.
Only required to refresh the JSON. Source CIFs are supplied unmodified.
"""
from fractions import Fraction
from evidence import THIS,dump,sha
from checks import require

DATA=THIS/'crystals'
CODES={'Si':'9011998','Mg':'9012001','BaTiO3':'4124842','CO2-dry':'9007643'}
SECONDARY={'NaCl':'9003308','CsCl':'9008789','CaF2':'2300449','C':'2300702','Cu':'5000216','Fe':'9006587','graphite':'9011577'}
FRAGMENTS={'quartz':'9011493','NO3-ion':'9007554','CO3-ion':'9000965','PO4-ion':'9011924',
 'SO4-ion':'8107510','ClO4-ion':'9011079','SO3-ion':'2022090','ClO3-ion':'3000228'}
def prepare():
    import gemmi
    result={}
    for material,number in (CODES|SECONDARY|FRAGMENTS).items():
        f=DATA/(number+'.cif')
        block=gemmi.cif.read_file(str(f)).sole_block()
        require(block.name==number,'COD 文件编号不符')
        st=gemmi.make_small_structure_from_block(block)
        sg=st.spacegroup
        if material=='quartz':
            # COD 9011493 uses P 31 2 1 with a shifted origin. Its printed
            # operations control the coordinates. Prove equivalence to #152
            # by z(CIF)=z(standard)+1/6 without moving the printed atoms.
            sg=gemmi.find_spacegroup_by_name(st.spacegroup_hm)
            require(sg.number==152,'石英空间群编号不是 152')
            shift=gemmi.Op('x,y,z+1/6')
            transformed={ (shift*op*shift.inverse()).wrap().triplet()for op in sg.operations() }
            given={gemmi.Op(s).wrap().triplet()for s in st.symops}
            require(transformed==given and len(given)==6,'石英非标准原点与第 152 号空间群不同')
        def rational(x):
            # Mg 1/3 and 2/3 have five printed decimals on this special position.
            if material in ('Mg','graphite'):
                candidate=Fraction(x).limit_denominator(12)
                require(abs(candidate-x)<1.1e-5,'特殊位置的分数坐标不符')
                return float(candidate)
            return x
        coordinates=[]
        for site in st.get_all_unit_cell_sites():
            xyz=[round(rational(x)%1,9)for x in site.fract]
            coordinates.append([site.element.name,*xyz])
        params=list(st.cell.parameters)
        matrix=st.cell.orth.mat.tolist()
        host='qiserver.ugr.es' if material in SECONDARY or material in FRAGMENTS else 'www.crystallography.net'
        result[material]=dict(code=number,url=f'https://{host}/cod/{number}.cif',
            doi=block.find_value('_journal_paper_doi'),temperatureK=block.find_value('_diffrn_ambient_temperature'),
            group=sg.xhm(),number=sg.number,cell=params,orthogonalization_A=matrix,
            fractional=sorted(coordinates),sha256=sha(f),gemmi=gemmi.__version__)
        if material in FRAGMENTS:
            result[material]['sites']=[dict(label=t.label,element=t.element.name,fractional=list(t.fract),occupancy=t.occ)for t in st.sites]
            result[material]['pressure']=block.find_value('_diffrn_ambient_pressure')
            result[material]['operations']=len(sg.operations())
            if material=='quartz':
                result[material].update(shiftFromStandard=[0,0,'1/6'],symmetryAsPrinted=list(st.symops))
    return result
if __name__=='__main__':
    info=prepare();dump(DATA/'basis.json',info)
    for k,v in info.items():print(k,v['group'],v['cell'],len(v['fractional']))
