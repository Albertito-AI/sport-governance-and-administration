"""Independent arithmetic, data and local navigation checks. No network access."""
import hashlib
import re
import runpy
from fractions import Fraction
from itertools import product
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
CALC = runpy.run_path(str(HERE / 'evidence.py'))


def require(condition, note):
    if not condition:
        raise ValueError(note)


def ballot_checks():
    require(CALC['margins']() == ((18, 13, 8), (24, 15)), 'Source ballot')
    rows = list(CALC['tables'](*CALC['margins']()))
    # Independent enumeration by separately filling the entire first column.
    expected = {(a, 18-a, b, 13-b, c, 8-c, 18-a+b)
                for a, b, c in product(range(19), range(14), range(9)) if a+b+c == 24}
    require(len(rows) == len(set(rows)) == 105 and set(rows) == expected, 'Vote tables')
    counts = [sum(r[4] == i for r in rows) for i in range(9)]
    require(counts == [14-max(0, 6-i) for i in range(9)], 'Cell counts')
    for cap in range(32):
        limited = [r for r in rows if r[6] <= cap]
        require({r[4] for r in limited} ==
                set(range(max(0, 6-cap), min(8, 6+cap)+1)), f'Limit {cap}')
        if cap < 7:
            require(len(limited) == (1, 3, 6, 9, 13, 17, 22)[cap], 'Limited totals')
    require({r[4] for r in rows if r[6] == 1} == {5, 7}, 'Exactly one switch')
    for bad in [((18, 13, 8), (23, 15)), ((19, 21, -1), (24, 15))]:
        try:
            list(CALC['tables'](*bad))
        except ValueError:
            continue
        raise ValueError('Bad margin accepted')
    print('105 aggregate tables and 32 hypothetical limits checked.')


def award_checks():
    # Transcribed US$ amounts in thousands, in the order of the source rows.
    prizes = [30, 60, 90, 165, 180, 195, 270]
    assocs = [1560, 1870, 2180, 2455, 2610, 3015, 4290]
    counts = [16, 8, 4, 1, 1, 1, 1]
    rows = CALC['distributions']()
    require(len(rows) == 7, 'Schedule length')
    require([r[0] for r in rows] == ['Group stage','Round of 16','Quarter-finals',
                                     'Fourth','Third','Runner-up','Champion'], 'Positions')
    for j, (name, n, p, a, squad, all_a, all_p, share) in enumerate(rows):
        require((p, a, n) == (1000*prizes[j], 1000*assocs[j], counts[j]), name)
        require(squad == 23*p and all_a == n*a and all_p == n*squad, name)
        require(share == 1/(1+Fraction(a, 23*p)), name)
    a, p = sum(r[5] for r in rows), sum(r[6] for r in rows)
    require((a, p, a+p, 23*sum(r[1] for r in rows)) ==
            (61010000, 48990000, 110000000, 736), 'Award reconciliation')
    require(max(rows, key=lambda r:r[-1])[0] == 'Third', 'Top share')
    require(rows[4][-1] == Fraction(46,75) and rows[6][-1] == Fraction(207,350),
            'Third and champion')
    for m in range(1,101):
        order = sorted(range(7), key=lambda i: Fraction(prizes[i]*m, assocs[i]+prizes[i]*m))
        require(order == [0,1,2,6,5,3,4], f'Squad size {m}')
    print('Seven bands, 736 player allocations and 100 common squad sizes checked.')


def exercises():
    require((540*2-880, 950-540, 880-540) == (200, 410, 340), '01 booking')
    rows = list(CALC['tables']((12,9,5), (15,11)))
    require({r[4] for r in rows} == set(range(6)), '02 before')
    require({r[4] for r in rows if r[6] <= 1} == {2,3,4}, '02 revised')
    require({r[4] for r in rows if r[6] == 1} == {2,4}, '02 transfer')
    timely = set('ABCA')
    require(len(timely) == 3 and timely-{'C'} == {'A','B'}, '03 new partnerships')
    total = 12+18+15+5
    require((total-18, total-(18-14), total) == (32,46,50), '04 public minutes')
    cash, paid = 24000+36000, 18000+9000
    threshold = cash*3//10
    verified = 12000+6000-2000
    require((cash-paid, cash-paid+3000, threshold-verified, paid-3000-verified)
            == (33000,36000,2000,8000), '05 trust')
    def offers(reserve):
        return [x for x in range(1801)
                if x*10*12000 >= 10*720*18000 and 18000-10*x >= reserve]
    require(offers(7000) == list(range(1080,1101)), '06 opening')
    require(not offers(7500) and not offers(7201) and offers(7200) == [1080],
            '06 after release')
    print('Numerical checks on the six fictional exercises passed.')


def materials():
    files = sorted(HERE.glob('0?-*.md'))
    require(len(files) == 6, 'Six files')
    for i, file in enumerate(files, 1):
        text = file.read_text(encoding='utf-8')
        require(f'File {i:02}' in text and text.count('- **') == 3, file.name)
        require(text.count('<summary>Minute ') == text.count('</details>') == 2, file.name)
        require(text.count('](https://') == 2, file.name)
        markers = ['## What the record shows', '**Supported claim.**', '**Claim to test.**',
                   '## Where the inference fails', '## Committee brief', '<summary>Minute 20',
                   '<summary>Minute 35', '## Sources and limits', '**S1.**', '**S2.**']
        indices = [text.index(a) for a in markers]
        require(indices == sorted(indices), file.name)
    manifest = (HERE/'print.sha256').read_text(encoding='utf-8').splitlines()
    names = [f.name for f in files]+['International_Sports_Governance.pdf']
    require(manifest == [hashlib.sha256((HERE/n).read_bytes()).hexdigest()+'  '+n for n in names],
            'Source or booklet changed. Reconcile the print edition.')
    local, external = 0, set()
    for f in HERE.glob('*.md'):
        s = f.read_text(encoding='utf-8')
        require(s.count('<summary>') == s.count('</summary>') ==
                s.count('<details>') == s.count('</details>'), f.name)
        for dst in re.findall(r'\]\(([^)]+)\)', s):
            u = urlsplit(dst)
            if u.scheme:
                require(u.scheme == 'https' and u.hostname, dst)
                external.add(dst)
            else:
                p = (HERE/u.path).resolve()
                require(not u.netloc and not u.fragment and p.is_relative_to(HERE.parent)
                        and p.is_file(), dst)
                local += 1
    require(len(external) == 15, 'Review sources')
    for name, output in CALC['outputs']().items():
        require((HERE/'data'/name).read_bytes() == output.encode('utf-8'), name)
        if name.endswith('.svg'):
            require(ElementTree.fromstring(output).tag.endswith('}svg'), name)
    print(f'{local} local links resolved. {len(external)} distinct external references inventoried offline.')


if __name__ == '__main__':
    ballot_checks()
    award_checks()
    exercises()
    materials()
