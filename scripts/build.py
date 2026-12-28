#!/usr/bin/env python3
"""Build a usage dashboard from the Claude Code logs on this computer. Sends nothing anywhere."""
import argparse, collections, datetime, json, os, re, sys, webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent


def config_dir():
    return Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude')


def clean(model):
    """us.anthropic.claude-opus-4-5-20251101-v1:0 -> claude-opus-4-5"""
    m = re.search(r'claude-[a-z0-9.-]+', model or '')
    if not m:
        return re.sub(r'[^\w.:/-]', '', model or '') or 'unknown'
    return re.sub(r'(-\d{8})?(-v\d+)?$', '', m.group(0))


def responses(root):
    """Every response once. A streamed response is logged several times; the last count is the full one."""
    seen = {}
    for path in Path(root).rglob('*.jsonl'):
        with open(path, encoding='utf-8', errors='ignore') as f:
            for line in f:
                if '"usage"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                m = d.get('message') if isinstance(d, dict) else None
                if not isinstance(m, dict) or d.get('type') != 'assistant' or not d.get('timestamp'):
                    continue
                u = m.get('usage')
                if not isinstance(u, dict) or m.get('model') == '<synthetic>':
                    continue
                n = lambda k: u.get(k) or 0
                hour = (u.get('cache_creation') or {}).get('ephemeral_1h_input_tokens') or 0
                v = (n('input_tokens'), n('cache_creation_input_tokens') - hour, hour,
                     n('cache_read_input_tokens'), n('output_tokens'))
                key = (m['id'], d.get('requestId')) if m.get('id') else d.get('uuid')
                if key not in seen or v[4] >= seen[key][0][4]:
                    seen[key] = (v, clean(m.get('model')), d['timestamp'], u.get('speed'))
    return seen.values()


def price(table, model, v, speed):
    p = table['models'].get(model)
    if not p:
        return None
    long = table['long_prompt'].get(model)
    if long and sum(v[:4]) > long['over']:
        p = long['price']
    k = table['fast_multiplier'].get(model, 1) if speed == 'fast' else 1
    return [x * k for x in p]


def summarize(rows, table):
    days, models = {}, {}
    tokens, usd, nocache = [0] * 5, [0.0] * 5, 0.0
    unpriced = collections.Counter()
    for v, model, when, speed in rows:
        p = price(table, model, v, speed)
        if not p:
            unpriced[model] += sum(v)
            continue
        cost = [a * b / 1e6 for a, b in zip(v, p)]
        day = datetime.datetime.fromisoformat(when.replace('Z', '+00:00')).astimezone().date().isoformat()
        d = days.setdefault(day, [0.0, 0, 0, 0])
        for i, x in enumerate((sum(cost), sum(v), v[4], 1)):
            d[i] += x
        m = models.setdefault(model, [0.0, 0])
        m[0] += sum(cost)
        m[1] += sum(v)
        for i in range(5):
            tokens[i] += v[i]
            usd[i] += cost[i]
        nocache += (sum(v[:4]) * p[0] + v[4] * p[4]) / 1e6
    return {
        'asOf': datetime.date.today().isoformat(), 'pricesFrom': table['checked'],
        'days': [[k, round(d[0], 4), *d[1:]] for k, d in sorted(days.items())],
        'models': [[k, round(m[0], 4), m[1]] for k, m in sorted(models.items(), key=lambda a: -a[1][0])],
        'tokens': tokens, 'usd': [round(x, 4) for x in usd], 'nocache': round(nocache, 4),
        'unpriced': [[k, n] for k, n in unpriced.most_common() if n],
    }


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--out', default=str(Path.home() / 'claude-usage' / 'index.html'), help='where to write the page')
    a.add_argument('--open', action='store_true', help='open the page in the browser')
    a = a.parse_args()
    root = config_dir() / 'projects'
    data = summarize(responses(root), json.loads((HERE / 'prices.json').read_text(encoding='utf-8')))
    for m, n in data['unpriced']:
        print(f'NO PRICE: {m}, {n:,} tokens left out. Add it to {HERE / "prices.json"}')
    if not sum(data['usd']):
        sys.exit(f'No usage to show yet in {root}')
    page = (HERE / 'template.html').read_text(encoding='utf-8')
    assert page.count('/*DATA*/null') == 1
    out = Path(a.out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page.replace('/*DATA*/null', json.dumps(data, separators=(',', ':')).replace('<', '\\u003c')), encoding='utf-8')
    total, last = sum(data['usd']), data['days'][-1]
    print(f'Page: {out}')
    print(f'Total: ${total:,.2f} at API prices, {sum(data["tokens"]):,} tokens, {sum(d[4] for d in data["days"]):,} responses')
    print(f'Days: {data["days"][0][0]} to {last[0]}, {len(data["days"])} active')
    print(f'Latest day: ${last[1]:,.2f}, {last[2]:,} tokens')
    for m, c, n in data['models']:
        print(f'  {m}: ${c:,.2f}, {n:,} tokens')
    try:
        keep = json.loads((config_dir() / 'settings.json').read_text(encoding='utf-8')).get('cleanupPeriodDays', 30)
    except (OSError, ValueError, AttributeError):
        keep = 30
    print(f'Logs kept for: {keep} days')
    if a.open:
        webbrowser.open(out.as_uri())


if __name__ == '__main__':
    main()
