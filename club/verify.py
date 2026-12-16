"""Check the four fictional decisions, both catalogues and internal destinations."""
import hashlib
import re
import runpy
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = runpy.run_path(str(HERE / 'build.py'))


def require(test, label):
    if not test:
        raise ValueError(label)


def slug(heading):
    # The targeted headings contain plain text only, including the studio middle dot.
    return re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-')


def local(source, dest):
    url = urlsplit(dest)
    require(not (url.scheme or url.netloc or url.query or url.path.startswith('/')), dest)
    file = (source.parent/url.path).resolve() if url.path else source
    require(file.is_relative_to(ROOT) and file.is_file(), f'{source.name} -> {dest}')
    if url.fragment:
        targets = re.findall(r'^#+ (.+)$', file.read_text(encoding='utf-8'), re.M)
        require([slug(t) for t in targets].count(url.fragment) == 1, f'Heading in {dest}')


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.hrefs = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if 'id' in attr:
            require(attr['id'] not in self.ids, attr['id'])
            self.ids.add(attr['id'])
        if tag == 'a':
            self.hrefs.append(attr['href'])
        require(not set(attr).intersection({'action', 'src', 'srcset'}), tag)
        if tag not in {'meta', 'input'}:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        require(self.stack.pop() == tag, tag)


def verify():
    cases = sorted(HERE.glob('0?-*.md'))
    require(len(cases) == 4, 'Clinic count')
    files = cases+[HERE/'Club_Committee_Workbook.pdf']
    hashes = [hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name for p in files]
    require((HERE/'print.sha256').read_text(encoding='utf-8').splitlines() == hashes,
            'Reconcile PDF and source edits before updating the print manifest')
    for i, file in enumerate(cases, 1):
        case = file.read_text(encoding='utf-8')
        marks = [f'Week {i} · 25 minutes', '## The club file', '## Make the first decision',
                 '<summary>Minute 10', '<summary>Minute 17', '**Model entry.**',
                 '**Try one change.**', '## At your next meeting', '## Check the source']
        positions = [case.index(m) for m in marks]
        require(positions == sorted(positions) and case.count('](https://') == 1, file.name)
    links, sources = 0, set()
    for file in HERE.glob('*.md'):
        text = file.read_text(encoding='utf-8')
        require(text.count('<details>') == text.count('</details>') ==
                text.count('<summary>') == text.count('</summary>'), file.name)
        for dest in re.findall(r'\]\(([^)]+)\)', text):
            if dest.startswith('https://'):
                sources.add(dest)
            else:
                local(file, dest)
                links += 1
    require(len(sources) == 4, 'Review public readings')
    for name, expected in BUILD['outputs']().items():
        require((HERE/name).read_bytes() == expected.encode('utf-8'), 'Rebuild '+name)
    rows, tools = BUILD['catalogue']()
    require(Counter(row['group'] for row in rows) == dict(W=4, S=12, B=22, A=7, I=6, E=6, H=3),
            'Collection counts')
    require(len({r['path'] for r in rows}) == len({r['code'] for r in rows}) == 60, 'Duplicates')
    require(set(tools) == {f'T{n:02}' for n in range(1,17)}, 'Tool count')
    for row in rows:
        local(ROOT/'README.md', row['path'])
        require(row['roles'] and (row['tool'] in tools or row['code']=='W03'), row['code'])
        if row['group']=='B':
            require(tools[row['tool']][1] in BUILD['read'](row['path']), row['code'])
    for label, name, _ in tools.values():
        local(ROOT/'README.md', name)
        with ZipFile(ROOT/name) as f:
            part = 'word/document.xml' if name.endswith('.docx') else 'xl/workbook.xml'
            require(part in f.namelist() and f.testzip() is None, label)
    page = Markup()
    page.feed((HERE/'Club_finder.html').read_text(encoding='utf-8'))
    page.close()
    require(not page.stack, page.stack)
    require({h for h in page.hrefs if not h.startswith('#')} == sources, 'HTML readings')
    require(all(h[1:] in page.ids for h in page.hrefs if h.startswith('#')), 'HTML anchors')
    require(all(r['code'] in page.ids for r in rows[:4]), 'Four embedded weeks')
    print(f'{links} local Markdown links resolved. Four source addresses matched offline.')
    print('57 cases, three hearings and 16 instrument packages checked. Generated files match.')


if __name__ == '__main__':
    verify()
    runpy.run_path(str(HERE/'check_decisions.py'))['main']()
