"""Verify the academy from a repository checkout with Python 3.10+."""
import hashlib
import re
import runpy
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(p):
    return p.read_text(encoding='utf-8')


def materials():
    sources = sorted(HERE.glob('0?-*.md'))
    require(len(sources) == 6, 'Six seminars expected')
    editions = sources + [HERE/'Sports_Ethics_Academy.pdf']
    lines = [hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name for f in editions]
    require(read(HERE/'print.sha256').splitlines() == lines, 'Reconcile workbook and seminars')
    for i, f in enumerate(sources, 1):
        t = read(f)
        require(t.count('- **') == 3 and t.count('](https://') == 1, f.name)
        markers = [f'Seminar E{i:02} · 40 minutes', '## The file', '## Three voices',
                   '## Before the vote', '<summary>Minute 14', '<summary>Minute 26',
                   '**First decision.**', '**Revised decision.**', '**Strongest dissent.**',
                   '**Minute for the record.**', '**Reverse one fact.**',
                   '## At your next meeting', '## Read against the rule']
        positions = [t.index(m) for m in markers]
        require(positions == sorted(positions) and t.count('<details>') == 2, f.name)
        require(']('+f.name+')' in read(HERE/'README.md'), 'Missing course link')
    links, external = 0, set()
    for f in HERE.glob('*.md'):
        t = read(f)
        require(t.count('<details>') == t.count('</details>') ==
                t.count('<summary>') == t.count('</summary>'), f.name)
        for target in re.findall(r'\]\(([^)]+)\)', t):
            u = urlsplit(target)
            if u.scheme:
                require(u.scheme == 'https' and u.hostname, target)
                external.add(target)
                continue
            p = (HERE/u.path).resolve() if u.path else f
            require(not u.netloc and not u.query and p.is_relative_to(ROOT)
                    and p.is_file(), f'{f.name} {target}')
            if u.fragment:
                heads = re.findall(r'^#+ (.*)$', read(p), re.M)
                anchors = [re.sub(r'[^\w -]', '', h.lower()).replace(' ', '-') for h in heads]
                require(anchors.count(u.fragment) == 1, target)
            links += 1
    require(len(external) == 9, 'Check reading list')
    print(f'Six seminars. {links} local links resolved. Nine source addresses inventoried.')


def hearing():
    t = read(HERE/'hearing.md')
    # Extract actual table entries from the text a reader sees.
    people = re.findall(r'^\| (\w+) \| ([A-H]) \| (\d+) \| (Yes|No) \| (Yes|No) \|$', t, re.M)
    require(len(people) == 8 and ''.join(r[1] for r in people) == 'ABCDEFGH', 'Delegate file')
    hall = {code: int(cost) for _, code, cost, _, _ in people}
    require(sum(hall.values()) == 520, 'Hall cost')
    previous = {p[1] for p in people if p[4]=='Yes'}
    willing = {p[1] for p in people if p[3]=='Yes'}
    require(willing == set('BDEFH') and previous == set('BE'), 'Permission ledger')
    districts = {p[1]: p[0] for p in people}
    require([districts[k] for k in hall] ==
            [d for d in ('North','South','Islands','West') for _ in range(2)], 'Districts')
    for stage, fee in enumerate((50, 50, 51)):
        if stage:
            willing.discard('B')
        options = {}
        for n in range(3):
            for remote in combinations(sorted(willing), n):
                cost = 80+sum(v for k,v in hall.items() if k not in remote)
                if n:
                    cost += fee+10*n
                cover = len({d for k,d in districts.items() if k not in remote}) == 4
                if cover and cost <= 520:
                    options[''.join(remote)] = cost
                if stage == 1 and n == 2:
                    rule = ('No Islands delegate in the hall' if not cover else
                            'Beyond both ceilings' if cost > 520 else
                            'Cancel the clinic' if cost > 500 else 'Keep the clinic')
                    row = f"| {' and '.join(remote)} | {cost} | {len(previous.intersection(remote))} | {rule} |"
                    require(row in t, row)
        require(len(options) == (7, 4, 3)[stage], 'Feasible plans')
        keep = {pair for pair, cost in options.items() if cost <= 500}
        require(keep == ({'BE','BF','DE'}, {'DE'}, set())[stage], 'Plans keeping the clinic')
        print('Stage', stage+1, 'affordable options', options, 'clinic kept', len(keep))


if __name__ == '__main__':
    materials()
    hearing()
    runpy.run_path(str(HERE/'seminars.py'))['main']()
