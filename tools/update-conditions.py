#!/usr/bin/env python3
"""Write www/conditions.json: how much of each resort is open.

Reads the OnTheSnow state snow-report tables (one request per state) and records open/total
trails and lifts for the resorts on the dashboard. Standard library only.

    python3 tools/update-conditions.py [output.json]

Run it on a schedule (every 30 minutes is plenty). The page works without the file; it just
leaves the "open" figure out.
"""
import html, json, os, re, sys, tempfile, time, urllib.request

# dashboard resort id -> OnTheSnow path (state/resort)
RESORTS = {
    'whitetail':   'pennsylvania/whitetail-resort',
    'liberty':     'pennsylvania/liberty',
    'roundtop':    'pennsylvania/roundtop-mountain-resort',
    'sevensprings': 'pennsylvania/seven-springs',
    'hiddenvalley': 'pennsylvania/hidden-valley-resort',
    'jackfrost':   'pennsylvania/jack-frost',
    'wisp':        'maryland/wisp',
    'bryce':       'virginia/bryce-resort',
    'massanutten': 'virginia/massanutten',
    'wintergreen': 'virginia/wintergreen-resort',
    'homestead':   'virginia/the-homestead-ski-area',
    'timberline':  'west-virginia/timberline-four-seasons',
    'canaan':      'west-virginia/canaan-valley-resort',
    'snowshoe':    'west-virginia/snowshoe-mountain-resort',
    'winterplace': 'west-virginia/winterplace-ski-resort',
}
UA = 'Mozilla/5.0 (compatible; mountain-cams/1.0; +https://github.com/workhardbekind/mountain-cams)'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'www', 'conditions.json')

text = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
FRAC = re.compile(r'^(\d+|[–—-])\s*/\s*(\d+)$')

def fetch(state):
    req = urllib.request.Request(f'https://www.onthesnow.com/{state}/skireport', headers={'User-Agent': UA, 'Accept': 'text/html'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')

def parse(page):
    """{'state/resort': {...}} for every resort row in a state page."""
    heads = [text(t) for t in re.findall(r'<th[^>]*>(.*?)</th>', page, re.S)]
    if 'Lifts' not in heads or 'Runs' not in heads or heads.index('Lifts') > heads.index('Runs'):
        raise ValueError('table layout changed (no Lifts/Runs columns)')
    rows = {}
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', page, re.S):
        m = re.search(r'href="/([a-z-]+/[a-z0-9-]+)/skireport"', tr)
        if not m or m.group(1) in rows:
            continue
        cells = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
        fr = [FRAC.match(text(c)) for c in cells]
        fr = [f for f in fr if f]
        if len(fr) < 2:
            continue
        num = lambda s: int(s) if s.isdigit() else None
        (lo, lt), (ro, rt) = fr[-2].groups(), fr[-1].groups()
        note = re.search(r'</a>\s*<div[^>]*>(.*?)(?:<span|</div>)', cells[0], re.S)
        rows[m.group(1)] = {'runsOpen': num(ro), 'runsTotal': int(rt), 'liftsOpen': num(lo), 'liftsTotal': int(lt),
                            'note': text(note.group(1)) if note else ''}
    return rows

def main():
    try:
        with open(OUT, encoding='utf-8') as f:
            resorts = json.load(f).get('resorts', {})
    except (OSError, ValueError):
        resorts = {}
    now, failed = int(time.time()), []
    for state in sorted({p.split('/')[0] for p in RESORTS.values()}):
        try:
            rows = parse(fetch(state))
        except Exception as e:  # keep the last good numbers for this state
            failed.append(f'{state}: {e}')
            continue
        for rid, path in RESORTS.items():
            if path.startswith(state + '/'):
                if path in rows:
                    resorts[rid] = dict(rows[path], at=now)
                else:
                    failed.append(f'{path}: not listed')
        time.sleep(1)
    out = {'updated': now, 'source': 'OnTheSnow', 'resorts': {k: v for k, v in resorts.items() if k in RESORTS}}
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(OUT)), suffix='.tmp')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(out, f, separators=(',', ':'))
    os.chmod(tmp, 0o644)
    os.replace(tmp, OUT)
    for msg in failed:
        print(time.strftime('%Y-%m-%d %H:%M'), 'conditions:', msg, file=sys.stderr)
    return 1 if failed else 0

if __name__ == '__main__':
    sys.exit(main())
