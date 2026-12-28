"""python3 tests/test_all.py [folder to keep the demo page in]"""
import json, os, random, subprocess, sys, tempfile, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import build

TABLE = json.loads((ROOT / 'scripts' / 'prices.json').read_text())
M = 1_000_000


def line(i, model, day='2026-01-05T12:00:00.000Z', inp=0, w5=0, w1=0, read=0, out=0, speed='standard'):
    return json.dumps({'type': 'assistant', 'requestId': f'r{i}', 'timestamp': day, 'message': {
        'id': f'm{i}', 'model': model, 'usage': {'input_tokens': inp, 'cache_creation_input_tokens': w5 + w1,
        'cache_creation': {'ephemeral_1h_input_tokens': w1}, 'cache_read_input_tokens': read,
        'output_tokens': out, 'speed': speed}}})


def run(lines, name='out'):
    d = Path(tempfile.mkdtemp())
    (d / 'projects' / 'p').mkdir(parents=True)
    (d / 'projects' / 'p' / 's.jsonl').write_text('\n'.join(lines), encoding='utf-8')
    data = build.summarize(build.responses(d / 'projects'), TABLE)
    out = d / name / 'index.html'
    r = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'build.py'), '--out', str(out)],
                       env={**os.environ, 'CLAUDE_CONFIG_DIR': str(d)}, capture_output=True, text=True)
    return data, r, out


def total(*lines):
    return round(sum(run(lines)[0]['usd']), 4)


assert total(line(1, 'claude-opus-5-6', inp=M, w5=M, w1=M, read=M, out=M)) == 37.2
assert total(line(1, 'claude-opus-5-6', out=M, speed='fast')) == 40
assert total(line(1, 'claude-haiku-5-5', read=100_000, out=M)) == 0.501
assert total(line(1, 'claude-haiku-5-5', read=100_001, out=M)) == 2.505
assert total(line(1, 'claude-opus-5-6', out=5), line(1, 'claude-opus-5-6', out=M)) == 20, 'streamed twice, counted once'
for a, b in {'claude-sonnet-4-20250514': 'claude-sonnet-4', 'us.anthropic.claude-opus-4-5-20251101-v1:0': 'claude-opus-4-5',
             'claude-haiku-4-5@20251001': 'claude-haiku-4-5', 'claude-opus-4-6[1m]': 'claude-opus-4-6'}.items():
    assert build.clean(a) == b, a
data, r, out = run([line(1, 'claude-opus-5-6', out=M), line(2, 'claude-new-9', out=M), 'not json "usage"'])
assert r.returncode == 0 and 'NO PRICE: claude-new-9' in r.stdout and out.exists() and 'Logs kept for: 30' in r.stdout, r
assert data['unpriced'] == [['claude-new-9', M]]
r = run([])[1]
assert r.returncode == 1 and 'No usage to show yet' in r.stderr, r

if len(sys.argv) > 1:  # made-up usage for a demo page
    rnd, lines, i = random.Random(7), [], 0
    for day in range(45):
        d = datetime.date(2026, 11, 1) + datetime.timedelta(day)
        for _ in range(int(rnd.choice([0, 20, 60, 90, 150]) * (0.5 + day / 45))):
            i += 1
            lines.append(line(i, rnd.choices(['claude-opus-5-6', 'claude-sonnet-5-6', 'claude-haiku-5-5'], [6, 3, 1])[0],
                              f'{d}T18:00:00.000Z', 3, 2500, 0, rnd.randint(40_000, 220_000), rnd.randint(200, 2500)))
    _, r, out = run(lines)
    Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)
    (Path(sys.argv[1]) / 'index.html').write_text(out.read_text(encoding='utf-8'), encoding='utf-8')
    print(r.stdout)
print('all passed')
