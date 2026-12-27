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
    app=profile.install(args.repo,NEW,'upgraded')
    assert app!=oldapp and sha(oldapp/'distribution.json')==OLD
    print('UPGRADED COPY SECURED',profile.cap(),flush=True)
if __name__=='__main__':
    main()
