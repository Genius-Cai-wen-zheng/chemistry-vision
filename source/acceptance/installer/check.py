"""Shared helpers. Use run.py to allocate a fresh isolated test directory."""
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import time
import tomllib
import zipfile
from pathlib import Path
if not __debug__:
    raise RuntimeError('Please run without Python optimization flags.')
W = Path(os.environ['CV_TEST_DIR']).resolve(strict=True)
repo = Path(os.environ['CV_TEST_REPO']).resolve(strict=True)
if not (W / '.test-session').is_file() or (W / '.test-session').read_text().strip() != os.environ['CV_TEST_SESSION']:
    raise RuntimeError('Use run.py to start a fresh test session.')
if W.is_relative_to(repo) or repo.is_relative_to(W):
    raise RuntimeError('Test directory must be outside the release tree.')
arch = {'x86_64': 'amd64', 'amd64': 'amd64', 'aarch64': 'arm64', 'arm64': 'arm64'}[platform.machine().lower()]
host = platform.system().lower() + '-' + arch
runtime = 'runtime/' + host + '/chemview'
temp = W / 'temp'
commands = temp / 'commands'
home = temp / "课堂 Teacher's 课件 A"
area = home / 'ChemistryVision'
cfg = home / '.kimi-code'
default_old = home / '.kimi'
share = home / '旧版 配置'
dest = 'skills/high-school-chemistry'


def put(p, b):
    assert p.resolve().is_relative_to(W)
    p.parent.mkdir(exist_ok=True, parents=True)
    p.write_bytes(b if isinstance(b, bytes) else b.encode())


def save(p, d):
    put(p, json.dumps(d, ensure_ascii=False, indent=2) + '\n')


def read(p):
    return json.loads(p.read_bytes())


def sha(p):
    with p.open('rb') as h:
        return hashlib.file_digest(h, 'sha256').hexdigest()


def tree(p):
    return {f.relative_to(p).as_posix(): sha(f) for f in sorted(p.rglob('*')) if f.is_file()}


def out(*args):
    print(*args, flush=True)


def env(**k):
    return dict({'PATH': str(commands), 'LANG': 'C.UTF-8', 'HOME': str(home), 'TMPDIR': str(home / 'tmp'), 'XDG_CONFIG_HOME': str(home / 'tmp/config'), 'XDG_CACHE_HOME': str(home / 'tmp/cache'), 'KIMI_CODE_TELEMETRY': 'false'}, **{i: str(v) for i, v in k.items()})


def run(*args, en=None, cwd=None, code=0, stdin='', quiet=False):
    t = time.monotonic()
    res = subprocess.run(args, cwd=cwd or W, env=en or env(), capture_output=True, input=stdin, text=True, timeout=200)
    if not quiet or (code is not None and res.returncode != code):
        out('$', *args, 'rc', res.returncode, 'time', round(time.monotonic() - t, 2), 's')
        out(res.stdout.strip(), res.stderr.strip())
    if code is not None:
        assert res.returncode == code, (res.returncode, code)
    return res


def install(*args, en=None, base=None, code=0):
    p = run('/bin/sh', (base or repo) / 'install.sh', *args, en=en, code=code)
    if p.returncode == 0:
        return json.loads(p.stdout.strip().splitlines()[-1])
    return p


def details():
    target = read(W / 'target.json')
    app = Path(target['app'])
    binary = Path(target['binary'])
    work = area / 'Kimi-Work' / app.name
    assert app.resolve().is_relative_to(home) and binary.parent == app
    return (app, binary, work)


def cap():
    size = 1024 * int(subprocess.check_output(['/usr/bin/du', '-sk', str(W)]).split()[0])
    out('Temporary bytes including all evidence', size, 'limit', int(1.6 * 2 ** 30))
    assert size <= 1.6 * 2 ** 30


def guard():
    assert sha(repo / 'distribution.json') == os.environ['CV_TEST_SHA256'], 'Build changed during testing'
    manifest = read(repo / 'distribution.json')
    return manifest


def verify_pkg(man):
    assert len(man['binaries']) == 6
    count = 0
    for line in (repo / 'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        q = (repo / name).resolve()
        assert q.is_relative_to(repo) and sha(q) == digest, name
        if name.startswith('payload/'):
            assert man['payload'][name] == digest
        if name.startswith('runtime/'):
            assert man['binaries'][name.split('/')[1]] == digest
        count += 1
    expanded = sum((x.file_size for k in man['payload'] for x in zipfile.ZipFile(repo / k).infolist()))
    out('distribution', sha(repo / 'distribution.json'), 'checksums', count, 'platforms', sorted(man['binaries']), 'version', man['version'], 'parts', len(man['payload']), 'files', len(man['files']), 'unzipBytes', expanded)
    assert count >= 6 and sha(repo / 'distribution.json') + '  distribution.json' in (repo / 'SHA256SUMS').read_text().splitlines()
    for system, digest in man['binaries'].items():
        path = repo / 'runtime' / system / ('chemview.exe' if system.startswith('windows-') else 'chemview')
        assert sha(path) == digest, system
    for k, h in man['payload'].items():
        assert (repo / k).resolve().is_relative_to(repo / 'payload') and sha(repo / k) == h, k
    assert expanded < 1.54 * 2 ** 30, 'Release size exceeds the budget for this test suite.'
    assert (repo / runtime).stat().st_mode & stat.S_IXUSR, 'Use an executable checkout of this release.'
    assert (repo / 'AGENTS.md').is_file() and (repo / 'README.md').is_file()
    assert len(man['payload']) == len(list((repo / 'payload').glob('*.zip')))
    save(W / 'package.json', dict(sha256=sha(repo / 'distribution.json'), files=len(man['files']), binaries=man['binaries'], platform=host, volumes=len(man['payload']), uncompressedBytes=expanded, checksums=count))


def prep():
    man = guard()
    assert not temp.exists()
    (home / 'tmp').mkdir(exist_ok=True, parents=True)
    verify_pkg(man)
    # Build a deterministic PATH without the host's Kimi CLI or any user-defined tool.
    commands.mkdir()
    for command in ('uname', 'cut', 'grep', 'dirname', 'chmod', 'sh', 'sha256sum', 'shasum'):
        location = shutil.which(command, path='/usr/bin:/bin')
        if location:
            (commands / command).symlink_to(location)
    assert not shutil.which('kimi', path=env()['PATH'])
    put(cfg / 'mcp.json', '{"mcpServers":{"teacher":{"command":"teacher-command","args":["先选","1"]}},"notes":{"big":9007199254740993,"dec":1.05}}')
    put(cfg / 'config.toml', '# user setting\r\ntelemetry = false\r\n[[hooks]]\r\nevent = "SessionStart"\r\ncommand = "echo teacher"\r\n')
    put(cfg / 'skills/teacher/SKILL.md', 'private teacher skill')
    for sub in ('教案/本周 课件.txt', '个人资料/标记.txt', '题库/原创题.txt', '备课素材/常用资料.txt', '01-打开化学视界.command'):
        put(area / sub, '教师文件 原内容 绝不替换 ' + sub)
    save(W / 'originals.json', tree(home))
    save(W / 'initialMcp.json', read(cfg / 'mcp.json'))
    # Only the broken package has a copy of the launcher and the current native binary.
    bad = temp / '断档的测试仓库'
    for k in ('distribution.json', 'install.sh', runtime, 'SHA256SUMS'):
        put(bad / k, (repo / k).read_bytes())
        (bad / k).chmod(448)
    put(bad / sorted(man['payload'])[0], b'torn file')
    p = install(base=bad, code=1)
    assert '校验失败' in p.stderr and (not list((area / 'app').glob('*')))
    put(bad / runtime, b'bad')
    assert 'Cannot verify' in install(base=bad, code=1).stderr
    assert tree(home) == read(W / 'originals.json')
    shutil.rmtree(bad)
    d = install()
    assert d['version'] == man['version'] and d['workspace'] == str(area) and (d['files'] == len(man['files']))
    save(W / 'target.json', d)
    app, binary, work = details()
    assert app.name == man['version'] + '-' + sha(repo / 'distribution.json')[:10]
    assert sha(binary) == man['binaries'][host]
    assert sha(app / 'distribution.json') == sha(repo / 'distribution.json')
    assert len(list((app / 'skill').rglob('*.md'))) == 7
    assert tree(cfg / dest) == tree(app / 'skill') == tree(work / dest) == tree(repo / 'kimi-work' / dest)
    assert (work / 'cv-link').stat().st_mode & stat.S_IXUSR
    assert len(list(area.glob('*.command'))) == 11
    assert (area / '教案/空间结构与极性.docx').is_file()
    check()
    save(W / 'work_manifest.json', read(work / 'kimi.plugin.json'))
    save(W / 'code_mcp.json', read(cfg / 'mcp.json'))
    put(W / 'code_hook.toml', (cfg / 'config.toml').read_bytes())
    reg = tree(cfg)
    stamp = binary.stat().st_ino
    assert install() == d and reg == tree(cfg) and (binary.stat().st_ino == stamp)
    check()
    run(binary, 'doctor')
    run(binary, 'doctor', '--work-only')
    run(work / 'cv-link', 'verify')
    cap()
    out('INITIAL PACKAGE PASS')


def check(disconnected=False):
    orig = read(W / 'originals.json')
    for rel, h in orig.items():
        p = home / rel
        if p in (cfg / 'config.toml', cfg / 'mcp.json'):
            continue
        assert sha(p) == h, rel
    actual = read(cfg / 'mcp.json')
    config = tomllib.loads((cfg / 'config.toml').read_text())
    if disconnected:
        assert sha(cfg / 'config.toml') == orig['.kimi-code/config.toml']
        assert not (cfg / dest).exists()
    else:
        ent = actual['mcpServers'].pop('chemview')
        assert ent == {'args': ['mcp'], 'command': read(W / 'target.json')['binary'], 'deferred': True, 'toolTimeoutMs': 230000}
        assert len(config['hooks']) == 2
    assert actual == read(W / 'initialMcp.json')
    assert config['hooks'][0] == {'event': 'SessionStart', 'command': 'echo teacher'}
    out('Preserved', len(orig), 'originals. Disconnected?', disconnected)
if __name__ == '__main__':
    prep()
