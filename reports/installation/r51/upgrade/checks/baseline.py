"""Install the historical release into a previously nonexistent isolated home."""
from isolated import *
import argparse
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--old',required=True,type=Path)
    ap.add_argument('--session',required=True,type=Path)
    args=ap.parse_args()
    old=args.old.resolve()
    folder=args.session.resolve()
    assert sha(old/'distribution.json')==OLD and not folder.is_relative_to(old) and not old.is_relative_to(folder)
    profile=Profile(folder,create=True)
    shutil.copyfile(old/'distribution.json',folder/'historical.json')
    cf=profile.cfg
    put(cf/'mcp.json','{"mcpServers":{"teacher":{"command":"teacher-command","args":["原有配置","1"]}},"notes":{"big":9007199254740993,"dec":1.05}}')
    put(cf/'config.toml','# user setting\r\ntelemetry = false\r\n[[hooks]]\r\nevent = "SessionStart"\r\ncommand = "echo teacher"\r\n')
    put(cf/'skills/teacher/SKILL.md','课堂预置技能，保留原文。')
    save(folder/'before.json',dict(config=tree(cf),mcp=read(cf/'mcp.json')))
    app=profile.install(old,OLD,'old')
    assert sha(folder/'historical.json')==sha(app/'distribution.json')
    assert tree(cf/'skills/high-school-chemistry')==tree(app/'skill')
    work=profile.area/'Kimi-Work'/app.name
    assert (work/'cv-link').is_file()
    assert tree(cf/SKILL)==tree(app/'skill')==tree(work/SKILL)==tree(old/'kimi-work'/SKILL)
    save(folder/'old-work.json',tree(work))
    profile.cap()
    print('OLD COPY SECURED',flush=True)
if __name__=='__main__':
    main()
