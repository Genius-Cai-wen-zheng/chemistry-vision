"""Run the independent text-only scope suite without a client installation."""
from isolated_query import *
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import check_hooks,read_candidates,verify_pages,assess,observe_indexes

def run(repo,home,out,manifest,threads):
    assert __debug__ and len(manifest)==64
    assert not out.exists() and not out.is_symlink()
    assert not out.resolve().is_relative_to(repo.resolve())
    out.mkdir(parents=True)
    test=HERE/'independent.json'
    history=HERE/'original-347.json'
    assert len(set(row['question'] for row in obj(test)+obj(history)))==408
    with TemporaryDirectory(prefix='probe-',dir=home) as tmp:
        h=Path(tmp)/'isolated'
        provision(repo,h,manifest)
        with ThreadPoolExecutor(max_workers=threads) as pool:
            jobs=[
              pool.submit(check_hooks.check,h,test,out/'focus.json',True),
              pool.submit(check_hooks.check,h,history,out/'historical.json',False),
              pool.submit(verify_pages.verify,h,test,HERE/'page-key.json',out/'source.json'),
              pool.submit(verify_pages.verify,h,test,HERE/'cross-volume-key.json',out/'cross-volume-source.json'),
              pool.submit(read_candidates.run,h,test,out/'mcp.json'),
              pool.submit(read_candidates.run,h,HERE/'keyword-probes.json',out/'keywords.json'),
              pool.submit(observe_indexes.observe,h,test,out/'opens.json')]
            for job in jobs:job.result()
        assert sha((repo/'distribution.json').read_bytes())==manifest
    assess.score(out,out/'report.json')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--sha256',required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--scratch',type=Path,default=None)
    p.add_argument('--workers',type=int,choices=(1,2),default=1)
    a=p.parse_args()
    run(a.repo,a.scratch or a.out.parent,a.out,a.sha256,a.workers)
