"""仅损坏本次测试私有副本，检查校验、修复和修复版复用。"""
from check import *
import resource
app, binary, work = details()
guard()
assert sha(repo / 'distribution.json') == sha(app / 'distribution.json')
assert app.resolve().is_relative_to(temp) and binary.resolve().is_relative_to(temp)
# Delete resources only from this test's managed installation to model a failed disk.
# Keep the original check manifest, executable, marker and a tiny modified file.
chosen = app / 'skill/SKILL.md'
put(chosen, '人为模拟损坏，但原文件亦需保留')
assert '校验失败' in run(binary, 'doctor', code=1).stderr
for key in read(app / 'distribution.json')['files']:
    p = app / key
    assert p.resolve().is_relative_to(app)
    if p != chosen:
        p.unlink()
binary.unlink()
cap()
target = install('--v2')
save(W / 'repair-target.json', target)
repaired = Path(target['app'])
assert repaired != app and repaired.parent == app.parent
assert read(area / 'current.json')['build'] == repaired.name
assert read(cfg / 'mcp.json')['mcpServers']['chemview']['command'] == target['binary']
assert chosen.read_text() == '人为模拟损坏，但原文件亦需保留'
run(target['binary'], 'doctor', '--v2')
run(target['binary'], 'doctor', '--work-only')
run(work / 'cv-link', 'verify')
cap()
# 2 MiB per new file ceiling avoids a second complete library if installer is not idempotent.
# Healthy repair should be reused and require only rechecking, as in ordinary reinstall.


def limit():
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
res = subprocess.run(['/bin/sh', str(repo / 'install.sh'), '--v2'], cwd=W, env=env(), text=True, capture_output=True, timeout=150, preexec_fn=limit)
out('Repeated install after repair with 2MiB/new-file ceiling', res.returncode, res.stdout.strip(), res.stderr.strip())
assert res.returncode == 0 and json.loads(res.stdout.strip().splitlines()[-1]) == target
assert '正在校验并安装' not in res.stdout
out('PASS repaired directory reused')
assert not list(app.parent.glob('.install-*'))
assert chosen.read_text() == '人为模拟损坏，但原文件亦需保留'
assert read(area / 'current.json')['build'] == repaired.name
# Check that the repaired sibling also survives the removal of the broken original.
aside = temp / 'moved-damaged-build'
app.rename(aside)
try:
    res = subprocess.run(['/bin/sh', str(repo / 'install.sh'), '--v2'], cwd=W, env=env(), text=True, capture_output=True, timeout=150, preexec_fn=limit)
    assert res.returncode == 0 and json.loads(res.stdout.strip().splitlines()[-1]) == target
    assert not app.exists() and '正在校验并安装' not in res.stdout
    assert len([d for d in repaired.parent.iterdir() if d.is_dir()]) == 1
    out('PASS repaired directory reused after moving original out of app')
finally:
    aside.rename(app)
save(W / 'repair-results.json', dict(initial=app.name, repaired=repaired.name, oldFilesRetained=True, oldBridgeVerified=True, reusedWithOriginal=True, reusedWithoutOriginal=True))
run(target['binary'], 'disconnect', '--v2')
check(True)
cap()
out('REPAIR SEQUENCE COMPLETE')
