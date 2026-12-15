"""Offline checks for the seven case files and the combined hearing. Python 3.10+."""
import hashlib
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def require(ok, label):
    if not ok:
        raise ValueError(label)


class Inspect(HTMLParser):
    def handle_starttag(self, tag, attrs):
        require(tag not in {'iframe', 'object', 'embed', 'img', 'link', 'form'}, tag)
        require(not any(k in {'href', 'src', 'action', 'srcset'} for k, v in attrs), tag)


def check_course():
    links, outside = 0, set()
    files = sorted(HERE.glob('0?-*.md'))
    require(len(files) == 7, 'Expected seven seminars')
    for i, f in enumerate(files, 1):
        s = f.read_text(encoding='utf-8')
        require(f.name.startswith(f'{i:02}-') and f'Seminar {i:02}' in s, f.name)
        require(s.count('<details>') == s.count('</details>') == 2, f.name)
        positions = [s.index(tag) for tag in (
            '## The problem', '## The file', '## Three voices',
            '## Before the change', '<summary>Open at minute 18',
            '<summary>Open at minute 32', '## Read against the file')]
        require(positions == sorted(positions), f.name)
        require(s[positions[2]:positions[3]].count('- **') == 3, f.name)
        require('](https://' in s[positions[-1]:], f.name)
    for f in HERE.glob('*.md'):
        s = f.read_text(encoding='utf-8')
        require(s.count('<summary>') == s.count('</summary>') ==
                s.count('</details>') == s.count('<details>'), f.name)
        for dst in re.findall(r'\]\(([^)]+)\)', s):
            u = urlsplit(dst)
            if u.scheme:
                require(u.scheme == 'https' and u.hostname, dst)
                outside.add(dst)
            else:
                target = (HERE / u.path).resolve()
                require(not u.netloc and not u.fragment and
                        target.is_relative_to(ROOT) and target.is_file(), dst)
                links += 1
    require(len(outside) == 12, 'Review source inventory')
    html = (HERE/'Change_one_fact.html').read_text(encoding='utf-8')
    Inspect().feed(html)
    for line in (HERE/'print.sha256').read_text(encoding='utf-8').splitlines():
        expected, name = line.split('  ')
        require(name in [s.name for s in files] + ['Meridian_Games_Seminars.pdf'], name)
        require(hashlib.sha256((HERE/name).read_bytes()).hexdigest() == expected,
                f'{name} changed. Reconcile the print edition and the seven texts.')
    print(f'Seven seminars, 21 voices, {links} relative links, {len(outside)} external references. No network requests.')


def check_hearing():
    s = (HERE/'hearing.md').read_text(encoding='utf-8')
    rows = re.findall(r'^\| (Yes|No) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (Yes|No) \|$', s, re.M)
    require(len(rows) == 8 and len({row[:2] for row in rows}) == 8, 'Missing hearing option')
    for cash in [550, 549]:
        fits = []
        for yes, blocks, slots, cost, balance, allowed in rows:
            add = yes == 'Yes'
            k = int(blocks)
            # End times in minutes after 15.00, counting whole files per desk.
            regular = list(range(32, 65 + 8*k, 8))
            relief = list(range(40, 65, 8)) if add else []
            times = sorted(regular*2 + relief)
            paid = (90 if add else 0) + 60*k
            left = cash - 250 - paid
            require(9 + len(times) == int(slots) and paid == int(cost), 'Capacity or price')
            if cash == 550:
                require(left == int(balance) and (left >= 150) == (allowed == 'Yes'), 'Cash')
            if len(times) >= 15 and left >= 150:
                fits.append((add, k, times[14], times[14] + 30))
        require(fits == ([(True, 1, 72, 102)] if cash == 550 else []), 'Plan or deadline')
    print('Hearing verified for all eight plans at both cash levels.')


if __name__ == '__main__':
    check_course()
    check_hearing()
