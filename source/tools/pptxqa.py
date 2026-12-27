"""Reproduce the Open XML, model, media and rendering checks after building.

Default uses a generated nine-page teaching template with a named textbox, notes,
and reordered slide relationships. Pass --template to test another trusted deck.
Requires local .NET 8, LibreOffice, the Python test dependencies, and FFmpeg.
The first restore of the Open XML SDK may contact configured NuGet sources.
"""
import argparse, os, sys, tempfile, shutil, subprocess
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt

base=Path(__file__).resolve().parents[1]
work=base/'work'/'pptxqa'
def fixture(path):
    deck=Presentation()
    deck.slide_width=Inches(13+1/3)
    deck.slide_height=Inches(7.5)
    deck.core_properties.author='Chemistry Vision QA'
    deck.core_properties.title='课堂素材自动验收'
    for n in range(1,10):
        slide=deck.slides.add_slide(deck.slide_layouts[6])
        slide.notes_slide.notes_text_frame.text=f'测试模板第 {n} 页，插入后保留本备注。'
        txt=slide.shapes.add_textbox(Inches(.1),Inches(.01),Inches(5),Inches(.36))
        p=txt.text_frame.paragraphs[0]
        p.text=f'课堂演示 · {n}'
        p.font.size=Pt(14)
    deck.save(path)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template',type=Path)
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--wine',action='store_true')
    parser.add_argument('--skip-sdk',action='store_true')
    parser.add_argument('--rerender',type=Path,help='existing run inside work/pptxqa')
    opts=parser.parse_args()
    work.mkdir(exist_ok=True,parents=True)
    if not shutil.which('soffice'):raise SystemExit('LibreOffice must be on PATH')
    env=os.environ.copy()
    if not opts.skip_sdk:
        bundled=work/'bin/dotnet/dotnet'
        cli=bundled if bundled.is_file() else shutil.which('dotnet')
        if not cli:raise SystemExit('Install the .NET 8 SDK or specify --skip-sdk for rendering only.')
        root=Path(cli).resolve().parent
        env.update(CHEM_DOTNET_ROOT=str(root),DOTNET_ROOT=str(root),DOTNET_CLI_TELEMETRY_OPTOUT='1',
            DOTNET_CLI_HOME=str(work/'dot-home'),NUGET_PACKAGES=str(work/'nuget'),DOTNET_NOLOGO='1')
        for d in ['tmp','dot-home','nuget','checks']:(work/d).mkdir(exist_ok=True)
        for fn in ['Program.cs','sdk.csproj']:
            src=base/'tools'/'pptx_sdk'/fn
            dest=work/'checks'/fn
            if dest.exists() and src.read_bytes()==dest.read_bytes():continue
            if dest.exists():raise SystemExit(f'Use a clean work/pptxqa/checks directory. Kept {dest.name}')
            shutil.copy2(src,dest)
        subprocess.run([root/'dotnet','restore','checks/sdk.csproj','--nologo'],env=env,cwd=work,check=True)
    if opts.rerender:
        run=opts.rerender.resolve()
    else:
        with tempfile.TemporaryDirectory(dir=work) as folder:
            src=opts.template
            if src is None:
                src=Path(folder)/'fixture.pptx'
                fixture(src)
            cmd=[sys.executable,'-u','tools/check_pptx.py','--template',str(src.resolve())]
            if opts.wine:
                if not env.get('WINEPREFIX'):raise SystemExit('Set WINEPREFIX to the test profile')
                cmd.extend(['--wine','--server',str(base/'dist/chemview.exe')])
            else:cmd.extend(['--server',str(base/'work/chemview')])
            if opts.full:cmd.extend(['--all-models','--all-vectors','--all-steps','--all-videos'])
            with subprocess.Popen(cmd,cwd=base,stdout=subprocess.PIPE,text=True,env=env)as p:
                first=p.stdout.readline().strip()
                print(first,flush=True)
                for line in p.stdout:print(line,end='',flush=True)
                if p.wait():raise SystemExit('MCP / package validation failed')
                if not first.startswith('Artifacts '):raise SystemExit('Missing artifact folder')
                run=Path(first.removeprefix('Artifacts ')).resolve()
    if not run.is_relative_to(work.resolve()) or not (run/'checks.json').is_file():
        raise SystemExit('Use a completed run within work/pptxqa.')
    check=[sys.executable,'-u','tools/check_pptx_render.py',str(run)]
    if opts.full:check.append('--all-render')
    if opts.skip_sdk:check.append('--skip-sdk')
    subprocess.run(check,cwd=base,check=True,env=env)
    print('QA directory',run)
if __name__=='__main__':main()
