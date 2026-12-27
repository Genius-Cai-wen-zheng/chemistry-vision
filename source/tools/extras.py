from pathlib import Path
s=''
a=[]
for t in ['12','3','45','History','Review','Projects','Structure','Context12','ReviewRest','Evidence','OrganicContext']:
 p=Path('src/extra'+t+'.js')
 if not p.exists() or 'export const extras' not in p.read_text():continue
 s+=f"import {{extras as e{t}}} from './extra{t}'\n"
 a.append(f"...e{t}")
Path('src/extras.js').write_text(s+"export const extras=["+', '.join(a)+"].sort((a,b)=>((a.ref[0]*1000+a.ref[1])-(b.ref[0]*1000+b.ref[1])))\n")
