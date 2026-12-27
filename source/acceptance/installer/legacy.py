"""按旧版、新版分别登记，再交换 PATH 检查 04 至 07 的实际目标。"""
from check import *
app, binary, work = details()
guard()
assert sha(repo / 'distribution.json') == sha(app / 'distribution.json')
other = env(KIMI_SHARE_DIR=share, KIMI_CODE_HOME=home / '未用的备用账户')
put(share / 'mcp.json', '{"mcpServers":{"teacher":{"command":"prior","args":["保留"]}}}')
orig = read(share / 'mcp.json')
before = tree(cfg)
assert install('--legacy', en=other) == read(W / 'target.json')
assert tree(cfg) == before and (not (home / '未用的备用账户').exists())
assert tree(default_old / dest) == tree(app / 'skill') and (not (share / dest).exists())
sv = read(share / 'mcp.json')['mcpServers']['chemview']
assert sv == {'command': str(binary), 'args': ['mcp']}
save(W / 'legacy-mcp.json', read(share / 'mcp.json'))
run(binary, 'doctor', '--legacy', en=other)
for n in ('04', '05', '06', '07'):
    s = next(area.glob(n + '*.command'))
    out(n, s.read_text())
    assert '--legacy' in s.read_text()
pr = run(next(area.glob('07*.command')), en=other)
assert not (default_old / dest).exists(), '07 failed to disconnect the explicitly installed legacy profile'
out('PASS explicit legacy then 07 disconnected correct profile')
assert read(share / 'mcp.json') == orig and (not (default_old / dest).exists()) and (not default_old.exists()) and (tree(cfg) == before)
assert not (home / '未用的备用账户').exists()
# Exercise only the version-detection branch, no external CLI or inference.
stub = home / 'bin/kimi'
put(stub, '#!/bin/sh\n[ "$1" = "--version" ] || exit 22\necho "kimi, version 1.51.0"\n')
stub.chmod(448)
stubenv = env(PATH=str(home / 'bin') + os.pathsep + str(commands), KIMI_SHARE_DIR=share)
run(binary, 'register', en=stubenv)
assert read(share / 'mcp.json')['mcpServers']['chemview'] == sv and tree(default_old / dest) == tree(app / 'skill')
beforeOld = tree(default_old)
assert '已有另一份' in run(binary, 'register', '--legacy', en=env(KIMI_SHARE_DIR=home / '冲突的旧配置'), code=1).stderr
assert beforeOld == tree(default_old)
run(binary, 'disconnect', en=stubenv)
assert read(share / 'mcp.json') == orig and (not default_old.exists())
run(binary, 'register', '--legacy', en=env())
assert tree(default_old / dest) == tree(app / 'skill') and read(default_old / 'mcp.json')['mcpServers']['chemview'] == sv
run(binary, 'disconnect', '--legacy')
assert not (default_old / 'skills').exists() and (not any(default_old.iterdir())) and (tree(cfg) == before)
run(binary, 'register', '--legacy', en=env(KIMI_SHARE_DIR='relative'), code=1)
out('Legacy registration and explicit disconnect passed')


def run_entries(profile, environment):
    for number in ('04', '05', '06', '07'):
        file = next(area.glob(number + '*.command'))
        assert '--' + profile in file.read_text(), file
        run(file, en=environment)
        if number != '07' and profile == 'legacy':
            assert tree(default_old / dest) == tree(app / 'skill') and tree(cfg) == before
        if number != '07' and profile == 'v2':
            assert read(cfg / 'mcp.json') == read(W / 'code_mcp.json') and (not (default_old / dest).exists())
# Install with 1.x on PATH, then remove that executable from PATH before all four launchers.
assert install(en=stubenv) == read(W / 'target.json')
assert read(share / 'mcp.json')['mcpServers']['chemview'] == sv
run_entries('legacy', env(KIMI_SHARE_DIR=share))
assert tree(cfg) == before and (not (default_old / dest).exists()) and (read(share / 'mcp.json') == orig)
# Install with no Kimi on PATH (2.x defaults), then expose only 1.x.
assert install() == read(W / 'target.json')
run_entries('v2', stubenv)
assert not (default_old / dest).exists() and read(share / 'mcp.json') == orig
check(True)
run(binary, 'register', '--v2')
assert tree(cfg) == before
save(W / 'path-change.json', {'explicitLegacy': True, 'autoLegacyThenMissing': True, 'v2ThenLegacy': True, 'checkedLaunchers': ['04', '05', '06', '07'], 'realCLI': False})
out('PATH SWITCH PASS')
