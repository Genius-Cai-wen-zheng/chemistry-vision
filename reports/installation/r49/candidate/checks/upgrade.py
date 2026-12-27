"""Perform the normal upgrade once, preserving all pre-existing teacher files."""
from seed import *
import argparse

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--session',type=Path,required=True)
    args=ap.parse_args()
    profile=Profile(args.session)
    box=profile.folder
    seed=read(box/'seed.json')
    oldapp=Path(read(box/'old.json')['app'])
    assert read(profile.area/'current.json')['build']==oldapp.name
    assert sha(oldapp/'distribution.json')==OLD
    assert tree(profile.cfg)==seed['oldConfig']
    assert not any((profile.area/'题库').iterdir())
    for sub,items in seed['documents'].items():
        assert tree(profile.area/sub)==items
    teacher=profile.area/'使用指南.txt'
    assert teacher.read_bytes().removeprefix(b'\xef\xbb\xbf')==(oldapp/'guides/使用指南.md').read_bytes()
    with teacher.open('ab') as f:f.write('\n本班教师批注 CV49 已校对。\n'.encode())
    def personal_copies():
        return {file.relative_to(profile.area).as_posix():dict(sha=sha(file),inode=file.stat().st_ino,
                      mtime=file.stat().st_mtime_ns) for file in (teacher,profile.area/'个人资料/说明.md')}
    prior=personal_copies()
    save(profile.folder/'guide-copy.json',prior)
    app=profile.install(args.repo,NEW,'upgraded')
    assert personal_copies()==prior
    assert app!=oldapp and sha(oldapp/'distribution.json')==OLD
    print('UPGRADED COPY SECURED',profile.cap(),flush=True)
if __name__=='__main__':
    main()
