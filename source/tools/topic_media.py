"""Hand-mapped supplementary 3D and experimental illustrations per lesson.
Keys are the canonical lesson and zero-based topic ordinal. Title and page
identity in the reading inventory are checked before attaching visual IDs.
"""
import json, re, collections
from pathlib import Path
def read(f):return json.loads(Path(f).read_text())
cards=read('src/cards.json')
lessons=read('src/books.json')['lessons']
coverage={}
for k in ['12','3','45']:coverage.update(read('tools/coverage/coverage'+k+'.json'))
assert set(cards)==set(coverage)
extras={}
def more(id,s):
 for kv in s.strip().split(';'):
  key,*ids=kv.split()
  for n in key.split(','):
   n=int(n)
   assert 0<=n<len(coverage[id]),(id,n)
   extra=extras.setdefault((id,n),[])
   extra.extend(t if t.startswith(('lab/','demos/','board/','explore/','table'))else 'lab/mol/'+t for t in ids)
more('111','5,6 artemisinin')
more('112','5,6 Cl2 Cl2/HCl;7,8 Cl2/HClO;9 HClO')
more('113','1,2 H2O CO2;8 caffeine')
more('132','0,5 SO2;3 CS2;6 H2SO4;7 SO2/SO3;8 SO2 SO3 H2SO4')
more('133','1 N2;2,3 N2 O2 NO NO2;4,5,6,7 NH3;9,10 HNO3 NO2 NO')
more('211','3,5 lab/cloud/1s lab/cloud/2p_z')
more('213','4,6 F2 Cl2 Br2/I2;5 Cl2 Br2 I2')
more('221','1 H2O H2 O2;2 lab/solid/NaCl;3 H2O/NH3 CH4;4 Cl2/HCl')
more('231','0 aspirin;2,3 CH4;4 C2H6 C3H8;5 C2H6/C2H4 C2H4/C2H2;7 CH3Cl CH2Cl2 CCl3H CCl4;8,9 CH3CH2OH CH3COOH lacticS;10 nButane/iButane nPentane/neoPentane iPentane/neoPentane')
more('232','1 CH4;4,5 C2H4;5 C2H4Br2 demos/organic/0;7 C6H6;8 C2H4 toluene;9 chloroethene styrene;10 isoprene;13 C2H4 C3H6 tetrafluoroethylene')
more('233','0,1,2 CH3CH2OH;4 CH3COOH;5 CH3COOH/CH3COOCH2CH3;6,7 glucoseLin/fructoseLin;8 alphamaltose/sucrose;9 glycine/alanineS glyala/alagly')
more('322','1 H2 I2;5 SO2/SO3;9,10 NO2/N2O4;13 CO O2')
more('323','1,2,9,10 demos/motion;7 H2O2;12 O2/O3 ClO')
more('421','0 H2;1 CH4;2 C2H4/C2H2')
more('422','1 CH4;2 C2H4/C2H2;3 C6H6 NH3;5 CH4/NH3 H2O/NH3;6 CO2 BF3 CH4 PCl5/SF6 CH3CH2OH CH3COOH;7 H2O/NH3;8 CO N2;9 CH4 CO2;10 halogenS/halogenR glyceraldehydeS/glyceraldehydeR lacticS/lacticR;11 alanineS/alanineR;12,14 H2O/CO2;13 H2O CCl4;17 C2H4/C2H2 BF3 HCl CO2')
more('424','0 H2O;4 F2 Cl2 Br2/I2;5 H2O/H2S;6 HF H2O NH3;7 adenine thymine guanine cytosine;8 oNitroPhenol/pNitroPhenol;12 H2O/H2S')
more('432','10 I2;11 CO2;12 H2O benzoic;18 CH4;19 C60 lab/solid/C lab/solid/graphite')
more('433','4 C60 lab/solid/graphite')
more('43P','0,4,5,6,7 artemisinin')
more('511','2 urea;4 artemisinin aspirin;5,6 C6H12 cyclohexene C6H6 CH3Cl CH3CH2OH;7 nPentane iPentane;8,9 CH3CH2OH/C6H5OH CH3CHO/CH3COCH3 CH3COOH/CH3COOCH2CH3 acetamide;10 aspirin;11 CH4 C2H6 C3H8;12,13,14 nPentane iPentane/neoPentane')
more('512','1 CH4 C2H4 C2H2;2,3,4 C2H6/C2H4 C2H4/C2H2;5 Cl2/HCl;7 nButane/iButane but1ene/trans2butene iPentane/neoPentane;8 cis2butene/trans2butene;9 alanineS/alanineR;10,11 CH3CH2OH/C6H5OH;12 isoprene cis2butene/trans2butene;13 acrylic')
more('513','0 CH4 C2H6 C3H8;1,3 demos/organic/9 CH3Cl CH2Cl2 CCl3H CCl4;2 demos/organic/10;4 C2H4/C2H2 C3H6 but1ene;6 C2H2 Br2;7 C2H4Br2;8 demos/organic/7 demos/organic/8;9 butadiene;10 C2H4 C3H6 C2H2;12 oXylene/mXylene oXylene/pXylene C6H6/toluene ethylbenzene;13 naphthalene pXylene terephthalic;14,15,16 C6H6/toluene;17 nitrobenzene;19 C6H6 C6H12;20 C6H6')
more('51P','1 halogenS/halogenR CH4;2 but1anol 2butanolS isoButanol tertbutanol prMethoxy iprMethoxy but1anol/isoButanol isoButanol/tertbutanol prMethoxy/iprMethoxy;3,4 but1anol/2butanolS 2butanolS;6 2butanolS/2butanolR')
more('521','0,1 demos/organic/0 demos/organic/7;2 C3H6 2chloropropane;3,4 pr1Br/pr1OH;5 pr1Br;6 demos/organic/1;7 demos/organic/2 demos/organic/3;9,10 C2H5Cl C2H5Br chloroethene tetrafluoroethylene;11 pr1Br/pr1OH;12 pr1Br C3H6;13,14 C2H5Br CH3CH2OH;15 dichloro11/dichloroethane')
more('522','0 C6H5OH/benzylalcohol CH3CH2OH/C6H5OH;1,2 CH3OH glycol glycerol;3 methylButanolS;4 CH3OH CH3CH2OH glycol;5,6,7 CH3CH2OH;8 demos/organic/5 board/12;9 pr1OH/pr2OH propanal/CH3COCH3;10 demos/organic/1 demos/organic/2 demos/organic/5;11,12 C6H5OH;13 CH3CH2OH/C6H5OH;14 C6H5OH C6H6;15 HCHO C6H5OH')
more('523','0 CH3CHO/CH3COCH3;1 propanal/CH3COCH3;2 HCHO CH3CHO benzaldehyde CH3COCH3;3,8 demos/organic/3;4 HCHO;5 CH3CHO demos/organic/4;6,7 CH3CHO;9,10 glucoseLin alphamaltose/sucrose;11 glucoseLin/fructoseLin;12 glucoseLin/glucoseA glucoseA/glucoseB;13 alphamaltose/sucrose;14 glucoseA glucoseB;15 ribose/deoxyribose;16 ribose/deoxyribose thymine/uracil;17,18 adenine thymine guanine cytosine uracil')
more('524','0 CH3COOH lacticS alanineS benzoic phenylacetic;1 CH3COOH benzoic;2 HCOOH oxalic terephthalic chloroacetic lacticS;3,4 CH3COOH;5 acetamide aceticAnhydride;6 methylformate methylAcetate CH3COOCH2CH3;7,9 demos/organic/5;8 glycerol;10 demos/organic/6;12 acetamide;13 CH3NH2 aniline aceticAnhydride;14 glycine/alanineS lysine phenylalanine methionine;15 glyala/alagly glutamic cysteine;16 glyala/alagly;21 CH3COOH/CH3COOCH2CH3 glycerol')
more('52P','0,1 ethylcyanoacrylate/butylcyanoacrylate methylcyanoacrylate octylcyanoacrylate;2,3,4 butylcyanoacrylate')
more('531','0 artemisinin;4 demos/organic/0 demos/organic/2;6 ethylcyanoacrylate/butylcyanoacrylate;7,9 benzoic benzylalcohol')
more('532','7 aspirin;9,11,12 isobutylcyanoacrylate butylcyanoacrylate/isobutylcyanoacrylate;10 nPentane;13 C6H6;14 C6H6/toluene')
more('533','1 styrene;3 C2H4 acrylonitrile methylmethacrylate;5 hexamethylene/adipic;6 butadiene styrene;8 chloroethene glycol/terephthalic;9 butylcyanoacrylate;11 lacticS;13 acrylic lacticS glycol/terephthalic explore/x5-lactate;14 styrene chloroethene;15 C6H5OH aniline HCHO')

# Additional examples in the same chapter and explicitly linked transfer examples.
more('231','7 demos/organic/12 demos/organic/13 demos/organic/14;8 demos/organic/98')
more('232','3 demos/organic/16 demos/organic/17;5 demos/organic/20 demos/organic/21;6 demos/organic/7 demos/organic/169;7 demos/organic/21;8 demos/organic/42 demos/organic/169;9 demos/organic/171 demos/organic/173;10 demos/organic/181 demos/organic/182;12 demos/organic/22;13 demos/organic/169 demos/organic/171 demos/organic/170 demos/organic/172;14 demos/organic/18 demos/organic/19 demos/organic/173')
more('233','1 demos/organic/69;2 demos/organic/69;3 demos/organic/72;4 demos/organic/98 demos/organic/99 demos/organic/103 demos/organic/102 demos/organic/100;6 demos/organic/92;7 demos/organic/96 demos/organic/90;8 demos/organic/93 demos/organic/94;13 demos/organic/100')
more('23P','1 demos/organic/93 demos/organic/95 demos/organic/97;4 demos/organic/95')
more('512','0 demos/organic/21 demos/organic/69 demos/organic/99;10 demos/organic/5 demos/organic/21;12 demos/organic/181;13 demos/organic/125')
more('513','1 demos/organic/15;2 demos/organic/18 demos/organic/19;5 demos/organic/20;6 demos/organic/30 demos/organic/31;7 demos/organic/21 demos/organic/25;8 demos/organic/24 demos/organic/32 demos/organic/34;9 demos/organic/36 demos/organic/37;10 demos/organic/169 demos/organic/170 demos/organic/174;11 demos/organic/38 demos/organic/39;15 demos/organic/42 demos/organic/50;16 demos/organic/50 demos/organic/51;17 demos/organic/43 demos/organic/48 demos/organic/49 demos/organic/44;19 demos/organic/45 demos/organic/46;20 demos/organic/45;21 demos/organic/26 demos/organic/35 demos/organic/47;22 demos/organic/39')
more('521','0 demos/organic/9 demos/organic/21 demos/organic/43 demos/organic/2;1 demos/organic/23 demos/organic/33;2 demos/organic/28;3 demos/organic/59 demos/organic/60;4 demos/organic/62 demos/organic/48;5 demos/organic/27;9 demos/organic/52 demos/organic/53;11 demos/organic/52;12 demos/organic/53;13 demos/organic/61;14 demos/organic/64 demos/organic/55 demos/organic/56;15 demos/organic/40 demos/organic/54 demos/organic/58 demos/organic/67 demos/organic/41')
more('522','5 demos/organic/62 demos/organic/65;6 demos/organic/64 demos/organic/66;7 demos/organic/69;9 demos/organic/70 demos/organic/71 demos/organic/86;10 demos/organic/62;13 demos/organic/73 demos/organic/74 demos/organic/75;14 demos/organic/76;15 demos/organic/76 demos/organic/194;17 demos/organic/68 demos/organic/63 demos/organic/57')
more('523','3 demos/organic/79 demos/organic/80;5 demos/organic/77 demos/organic/78;6 demos/organic/77;7 demos/organic/78;8 demos/organic/81 demos/organic/82;10 demos/organic/89 demos/organic/90 demos/organic/92;11 demos/organic/89;12 demos/organic/87 demos/organic/88;13 demos/organic/91 demos/organic/92;14 demos/organic/93 demos/organic/94 demos/organic/95;19 demos/organic/83')
more('524','3 demos/organic/101 demos/organic/116;4 demos/organic/104;5 demos/organic/116;6 demos/organic/108 demos/organic/109 demos/organic/107;7 demos/organic/6;8 demos/organic/113 demos/organic/114 demos/organic/115;10 demos/organic/107;12 demos/organic/118 demos/organic/119;13 demos/organic/120;14 demos/organic/121 demos/organic/122;15 demos/organic/123 demos/organic/124 demos/organic/125;20 demos/organic/104 demos/organic/105 demos/organic/117;21 demos/organic/113')
more('52P','1 demos/organic/186 demos/organic/187;3 demos/organic/186;6 demos/organic/112')
more('531','2 demos/organic/60 demos/organic/126 demos/organic/127;3 demos/organic/84 demos/organic/85;4 demos/organic/3 demos/organic/4 demos/organic/55 demos/organic/56;6 demos/organic/128 demos/organic/129 demos/organic/130 demos/organic/131 demos/organic/132;7 demos/organic/140;8 demos/organic/40 demos/organic/143 demos/organic/144;9 demos/organic/140;10 demos/organic/133 demos/organic/134 demos/organic/136 demos/organic/137 demos/organic/138;11 demos/organic/139 demos/organic/141 demos/organic/142;13 demos/organic/198 demos/organic/126;14 demos/organic/147 demos/organic/148 demos/organic/149 demos/organic/150;15 demos/organic/199 demos/organic/27 demos/organic/145 demos/organic/146')
more('532','6 demos/organic/69 demos/organic/77 demos/organic/101;7 demos/organic/110')
more('533','0 demos/organic/169;1 demos/organic/173;2 demos/organic/173 demos/organic/188;3 demos/organic/176 demos/organic/181 demos/organic/175;5 demos/organic/188;6 demos/organic/179 demos/organic/180;7 demos/organic/179 demos/organic/180;8 demos/organic/169 demos/organic/170 demos/organic/171 demos/organic/173;9 demos/organic/186;12 demos/organic/174;13 demos/organic/177 demos/organic/193 demos/organic/190;14 demos/organic/183 demos/organic/171 demos/organic/189 demos/organic/191;15 demos/organic/184 demos/organic/185')
more('53P','3 demos/organic/159 demos/organic/160;4 demos/organic/159 demos/organic/160;5 demos/organic/151 demos/organic/152 demos/organic/153;6 demos/organic/154 demos/organic/155;7 demos/organic/156 demos/organic/157 demos/organic/158')

# Supplementary crystal data, separately attributed in the model library.
more('424','9 lab/solid/ice-Ih')
more('431','6 lab/solid/Cu lab/solid/Mg;8 lab/solid/Si')
more('432','5 lab/solid/NaCl lab/solid/MgO;8 lab/solid/SiC lab/solid/Si lab/solid/quartz;9 lab/solid/C lab/solid/SiC lab/solid/Si;10 lab/solid/I2-crystal;11 lab/solid/CO2-dry;12 lab/solid/ice-Ih;14 lab/solid/blackP lab/solid/graphite;15 lab/solid/BaTiO3 lab/solid/quartz;18 lab/solid/Si')
# A match covers the core teaching illustration, not every word in an entry.
full={'422':[9,10], '43P':[6],'511':[9], '512':[9],'513':[4,13],'51P':[0,1],'521':[10],'522':[2,3],'523':[1,2,11],'524':[0,2,5]}
# A targeted illustration comes before existing contextual media. Keep the
# teaching inventory independent of the set of tools available at build time.
direct={}
for illustration in read('tools/additional_topics.json'):
 lid=illustration['lesson'];i=illustration['topic_index']
 assert cards[lid]['topics'][i][0]==illustration['page'],illustration
 for j in [i,*illustration.get('secondary',[])]:
  assert 0<=j<len(cards[lid]['topics'])
  direct.setdefault((lid,j),[]).append('explore/'+illustration['id'])
  full.setdefault(lid,[]).append(j)
for m in read('tools/verified_links.json'):
 lid=m['lesson'];j=m['topic_index']
 assert cards[lid]['topics'][j]==[m['page'],m['title']] and m['basis'] and m['visuals'],m
 direct.setdefault((lid,j),[]).extend(m['visuals'])
 full.setdefault(lid,[]).append(j)
out={}; counts=collections.Counter()
for lesson in lessons:
 id=lesson['id'];c=cards[id];values=coverage[id]
 assert len(c['topics'])==len(values),id
 out[id]=[]
 for i,((p,t),v) in enumerate(zip(c['topics'],values)):
  assert [v['page'],v['title']]==[p,t],(p,t,v)
  s=v['coverage']
  ids=direct.get((id,i),[])+['explore/'+k for k in v.get('modules',[])]
  ids.extend(u.lstrip('#')for u in v.get('tools',[]))
  ids.extend(extras.get((id,i),[]))
  ids=list(dict.fromkeys(ids))
  if i in full.get(id,[]):s='直接'
  elif ids and s=='原页':s='相关'
  if not ids:s='原页'
  hint=v.get('gap','') if s!='直接' else ''
  counts[s]+=1
  out[id].append(dict(mode=s,visuals=ids,hint=hint))
Path('src/coverage.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print('按主题定位',sum(counts.values()),counts,'活动关联',sum(len(t['visuals']) for ts in out.values()for t in ts))
