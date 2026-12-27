"""独立运行宿主的 JavaScript 预筛选、scope 分类和两套 Hook 命令。"""
from check import *
from collections import Counter
app, binary, work = details()
hook = tomllib.loads((cfg / 'config.toml').read_text())['hooks'][-1]
plugin = read(work / 'kimi.plugin.json')
assert plugin['hooks'][0]['matcher'] == hook['matcher']
assert hook['event'] == plugin['hooks'][0]['event'] == 'UserPromptSubmit'
corpus = Path(__file__).with_name('cases.json')
cases = read(corpus)
assert Counter((c['suite'] for c in cases)) == dict(original=86, added=40, adjacent=32)
pairs = [(c['suite'], c['expect'], c['q']) for c in cases]
js = 'const [pat,q]=JSON.parse(require("fs").readFileSync(0));let re=new RegExp(pat);console.log(JSON.stringify(q.map(s=>re.test(s))))'
matches = json.loads(run(os.environ['CV_TEST_NODE'], '-e', js, stdin=json.dumps([hook['matcher'], [q for _, _, q in pairs]], ensure_ascii=False), quiet=True).stdout)
results = []
for (suite, expect, q), outer in zip(pairs, matches, strict=True):
    inner = json.loads(run(binary, 'scope', q, quiet=True).stdout)
    result = outer and inner['matched']
    row = {'suite': suite, 'q': q, 'expect': expect, 'prefilter': outer, 'scope': inner['matched'], 'reason': inner['reason'], 'got': result, 'ok': expect == result}
    results.append(row)
    if not row['ok']:
        out('Miss' if expect else 'False positive', row)
save(W / 'scope-results.json', results)
out('Sample matrix sha256', sha(corpus))
for key in ('original', 'added', 'adjacent'):
    rows = [r for r in results if r['suite'] == key]
    out(key, sum((r['ok'] for r in rows)), '/', len(rows), dict(Counter(((r['expect'], r['got']) for r in rows))))


def check_hooks(text, typ='UserPromptSubmit', fmt='array'):
    event = {'hook_event_name': typ, 'prompt': [{'type': 'text', 'text': text}] if fmt == 'array' else text}
    outputs = []
    times = []
    for cmd, cwd in [(hook['command'], home), (plugin['hooks'][0]['command'], work)]:
        t = time.monotonic()
        proc = run('/bin/sh', '-c', cmd, cwd=cwd, stdin=json.dumps(event, ensure_ascii=False), quiet=True)
        times.append(round(time.monotonic() - t, 3))
        outputs.append(proc.stdout)
    assert outputs[0] == outputs[1], outputs
    parsed = json.loads(outputs[0])['hookSpecificOutput'] if outputs[0] else None
    out('Hooks', typ, fmt, repr(text[:65]), times, 'candidate IDs', re.findall('候选 (B\\d-[PD]\\d+)', str(parsed)), 'context?', bool(parsed))
    if parsed:
        assert parsed['hookEventName'] == typ and 'chemview' in parsed['additionalContext'] and ('老师代号X6D5' not in str(parsed))
    return parsed
hooks = []
for q, typ, fmt, expected in [('老师代号X6D5 用锌铜原电池解释盐桥的作用，可以再联网补充', 'UserPromptSubmit', 'array', True), ('带电橡胶棒靠近水流，为什么会偏转', 'UserPromptSubmit', 'str', True), ('只根据附件说明乙醇的用途', 'UserPromptSubmit', 'str', False), ('讲解电解质，不要查本机的化学库', 'UserPromptSubmit', 'array', False), ('如何检查汽车电池的健康度', 'UserPromptSubmit', 'str', False), ('高中化学', 'SessionStart', 'str', False), ('氨分子键角' + ' ' * 4800 + '不要调用chemview', 'UserPromptSubmit', 'str', False)]:
    h = check_hooks(q, typ, fmt)
    assert bool(h) == expected
    hooks.append(h)
live = []
for case, row in zip(cases, results, strict=True):
    if not (case.get('priorMiss') or not row['ok'] or (case['suite'] == 'adjacent' and (not case['expect']))):
        continue
    h = check_hooks(row['q'])
    live.append(dict(q=row['q'], expect=row['expect'], context=bool(h), sameOnBothHosts=True, ok=bool(h) == row['expect'], candidateIDs=re.findall('候选 (B\\d-[PD]\\d+)', str(h))))
save(W / 'hooks.json', dict(controls=hooks, regression=live))
out('HOOKS', sum((x['ok'] for x in live)), '/', len(live))
out('HOOKS TEST COMPLETE')
assert all((x['ok'] for x in live)) and all((row['ok'] for row in results)), 'See scope-results.json and hooks.json'
