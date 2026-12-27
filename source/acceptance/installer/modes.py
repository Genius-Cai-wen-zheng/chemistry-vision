"""以同一台虚拟教师电脑测试各安装模式、冲突保护与断开恢复。"""
from check import *
app, binary, work = details()


def same(*args, en=None):
    assert sha(repo / 'distribution.json') == sha(app / 'distribution.json')
    assert install(*args, en=en) == read(W / 'target.json')


def doctor(*args, **kwargs):
    return run(binary, 'doctor', *args, **kwargs)


def actions(*args, **kwargs):
    return run(binary, *args, **kwargs)
before = tree(cfg)
vert = home / '另一个教师 账户'
extra = env(KIMI_CODE_HOME=vert)
same('--work-only', en=extra)
assert not vert.exists() and tree(cfg) == before
run(next(area.glob('04*.command')), en=extra)
assert (work / 'kimi.plugin.json').exists()
# A user's edited file must neither be silently removed nor silently accepted as healthy.
foo = work / 'skills/high-school-chemistry/references/visuals.md'
prior = foo.read_bytes()
put(foo, b'my customized notes')
doctor('--work-only', code=1)
assert '已保留' in install('--work-only', en=extra, code=1).stderr
assert foo.read_bytes() == b'my customized notes' and (not vert.exists())
foo.unlink()
same('--work-only', en=extra)
assert foo.read_bytes() == prior and tree(cfg) == before
pointer = area / 'current.json'
pointer0 = pointer.read_bytes()
put(pointer, b'{"format":"teacher-original"}')
assert '已有其他' in install('--work-only', en=extra, code=1).stderr
assert pointer.read_bytes() == b'{"format":"teacher-original"}'
run(work / 'cv-link', 'verify', code=1)
put(pointer, pointer0)
assert tree(cfg) == before
same('--skill-only')
assert sha(cfg / 'config.toml') == read(W / 'originals.json')['.kimi-code/config.toml'] and (cfg / dest / 'SKILL.md').is_file()
assert read(cfg / 'mcp.json') == read(W / 'code_mcp.json')
doctor()
run(next(area.glob('06*.command')))
assert tree(cfg) == before
run(next(area.glob('05*.command')))
assert sha(cfg / 'config.toml') == read(W / 'originals.json')['.kimi-code/config.toml']
run(next(area.glob('06*.command')))
assert tree(cfg) == before
work0 = tree(work)
same('--offline-only', en=extra)
assert tree(cfg) == before and (not vert.exists()) and (tree(work) == work0)
run(next(area.glob('04*.command')), en=extra)
same('--v2')
assert tree(cfg) == before
check()
conflict = home / '受损 配置'
badenv = env(KIMI_CODE_HOME=conflict)
cases = [('mcp.json', b'{"mcpServers":'), ('mcp.json', b'{"mcpServers":{"other":{},"other":{}}}'), ('mcp.json', b'{"mcpServers":{"chemview":{"command":"teacher"}}}'), ('config.toml', b'[[hooks]]\n broken = '), (dest + '/SKILL.md', '同名教师文档'), ('.chemistry-vision-registration.json', b'{}')]
for name, data in cases:
    if conflict.exists():
        shutil.rmtree(conflict)
    put(conflict / name, data)
    snap = tree(conflict)
    actions('register', '--v2', en=badenv, code=1)
    assert tree(conflict) == snap
shutil.rmtree(conflict)
put(conflict / 'config.toml', 'hooks = []\n')
sn = tree(conflict)
actions('register', '--v2', en=badenv, code=1)
assert sn == tree(conflict)
actions('register', '--v2', '--skill-only', en=badenv)
assert (conflict / 'config.toml').read_text() == 'hooks = []\n' and tree(conflict / dest) == tree(app / 'skill')
actions('disconnect', '--v2', en=badenv)
assert sn == tree(conflict) and (not (conflict / 'skills').exists())
for name in (dest + '/references/extension.md', 'config.toml', 'mcp.json'):
    p = cfg / name
    raw = p.read_bytes()
    if name == 'config.toml':
        put(p, raw.replace(b'timeout = 8', b'timeout = 7'))
    elif name == 'mcp.json':
        obj = read(p)
        obj['mcpServers']['chemview']['args'] = ['faculty-modified']
        save(p, obj)
    else:
        put(p, '教师手写修改')
    snapshot = tree(cfg)
    actions('register', '--v2', code=1)
    actions('disconnect', '--v2', code=1)
    assert tree(cfg) == snapshot
    put(p, raw)
assert tree(cfg) == before
# Recreate a missing, registered file without changing other content.
(cfg / dest / 'references/extension.md').unlink()
actions('register', '--v2')
assert tree(cfg) == before
actions('disconnect', '--v2')
check(True)
actions('disconnect', '--v2')
check(True)
assert tree(work) == work0
actions('register', '--v2')
assert tree(cfg) == before
cap()
out('MODES AND CONFIGURATION PASS')
