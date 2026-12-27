"""Recreate the comparison structures' fractional positions from raw COD CIFs.
The ordinary audit uses the small checked-in JSON and needs no Gemmi runtime.
"""
from evidence import THIS,dump,sha
from checks import require

DATA=THIS/'crystals'
PAIRS={'MgO':'9000490','SiC':'1010995','I2-crystal':'1010091','blackP':'4307698'}

def prepare():
    import gemmi
    result={}
    for material,code in PAIRS.items():
        path=DATA/(code+'.cif')
        b=gemmi.cif.read_file(str(path)).sole_block()
        s=gemmi.make_small_structure_from_block(b)
        g=s.spacegroup
        require(g.number==int(b.find_value('_space_group_IT_number')),'空间群号不符')
        coords=[]
        for pos in s.get_all_unit_cell_sites():
            require(abs(pos.occ-1)<1.e-6,'非全占位')
            coords.append([pos.element.name,*[round(x%1,8)%1 for x in pos.fract]])
        require(len(coords)==8 and len(set(map(tuple,coords)))==8,'常规晶胞位置数异常')
        result[material]=dict(code=code,url='https://qiserver.ugr.es/cod/'+code+'.cif',
            doi=b.find_value('_journal_paper_doi'),temperatureK=b.find_value('_diffrn_ambient_temperature'),
            pressure_kPa=b.find_value('_diffrn_ambient_pressure'),Z=int(b.find_value('_cell_formula_units_Z')),
            group=g.xhm(),number=g.number,cell=list(s.cell.parameters),fractional=sorted(coords),
            sha256=sha(path),gemmi=gemmi.__version__)
    return result

if __name__=='__main__':
    info=prepare()
    dump(DATA/'pair-basis.json',info)
    for k,v in info.items():print(k,v['group'],v['cell'],v['fractional'])
