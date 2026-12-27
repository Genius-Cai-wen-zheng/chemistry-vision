"""Prepare offline CJK faces for the reference card renderer (Debian fonts-noto-cjk)."""
from fontTools.ttLib import TTFont
from pathlib import Path
fonts=Path('dist/data/fonts');fonts.mkdir(parents=True,exist_ok=True)
notice=[]
for kind in ('Regular','Bold'):
 f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+kind+'.ttc',fontNumber=2,recalcTimestamp=False)
 assert f['name'].getBestFamilyName()=='Noto Sans CJK SC'
 for i in [0,13,14]:
  txt=f['name'].getDebugName(i)
  if txt and txt not in notice:notice.append(txt)
 f.save(fonts/('NotoSansCJKsc-'+kind+'.otf'))
copyright_file=Path('/usr/share/doc/fonts-noto-cjk/copyright').read_text()
license=copyright_file.split('License: SIL-1.1')[-1].split('License: GPL-3+')[0].strip()
assert 'SIL OPEN FONT LICENSE' in license
notice.append('\n'.join('' if s.strip()=='.'else s.strip() for s in license.splitlines()))
Path('pack/licenses').mkdir(exist_ok=True)
Path('pack/licenses/Noto-CJK.txt').write_text('Noto Sans CJK SC\nhttps://github.com/notofonts/noto-cjk\n\n'+'\n\n'.join(notice)+'\n')

