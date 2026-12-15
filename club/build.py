"""Rebuild the reading directory and the downloadable case finder. Python 3.10+."""
import json
import re
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# All non-club files are linked to an existing, checked snapshot. The four
# new clinics are inside the downloaded file and need no network connection.
BASE = ('https://github.com/Albertito-AI/sport-governance-and-administration/blob/'
        '13b3208502c34d4dca3d5bd895fda75c143718f6/')
ROLES = dict(C='Chair', S='Secretary', T='Treasurer', O='Event organiser',
             P='Coach', M='Member representative', E='Communications lead')
GROUPS = {'W': 'Club committee', 'S': 'Decision Room', 'B': 'Book cases',
          'A': 'Meridian Games', 'I': 'International cases', 'H': 'Board hearings'}
MINUTES = {'W': 25, 'S': 25, 'B': 30, 'A': 45, 'I': 50}
# Reading recommendations. Roles refer to the intended learner.
AUDIENCES = {
    'W': 'SCO TO EM SP'.split(),
    'S': 'CT SM OP OM CM SO OP OM CT ET PT EM'.split(),
    'B': 'CS SM CO PS TC PM EM OM PT OS MP ME PM MS ES TC OM OT CS OP MS OM'.split(),
    'A': 'SC CT MC TO TC SM CS'.split(),
    'I': 'SO CE TO MS TC TM'.split(),
    'H': ['CTOM', 'CSTM'],
}
CLUB = [
    ('Volunteer handover', 'Record a hall booking, spending limit and deadline so a deputy can take over.', 1),
    ('Matched funding for a grant', 'Price volunteer hours and donated kit without counting the same gift twice.', 3),
    ('Photo permissions and consent', 'Decide which newsletter images can stay in print and online after a withdrawal.', None),
    ('Member retention', 'Check the possible return rates before allocating the spare court hour.', 9),
]
INTERNATIONAL = [
    ('Cricket at the Olympics', 'Decide how many seasons a single programme approval can support.', 1),
    ('Rugby World Cup hosts', 'Test a claim about secret ballot transfers against the published totals.', 2),
    ('Table tennis diplomacy', 'Test whether a return visit satisfies a grant condition.', 3),
    ('Pechstein and public hearings', 'Allow public scrutiny while protecting private details.', 14),
    ('FIFA recoveries', 'Trace a refund and challenge a duplicate invoice before releasing money.', 5),
    ('Women’s World Cup prizes', 'Negotiate a prize distribution with a minimum reserve.', 6),
]


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def table(name):
    rows = [s for s in read(name).splitlines() if s.startswith(('| [', '| T0', '| T1'))]
    return [[v.strip() for v in s[1:-1].split('|')] for s in rows]


def link(value):
    return re.fullmatch(r'\[(.+)\]\(([^)]+)\)', value).groups()


def h1(path):
    return read(path).splitlines()[0].removeprefix('# ')


def catalogue():
    tools = {key: (label, 'tools/'+url, use) for key, cell, use in table('tools/README.md')
             for label, url in [link(cell)]}
    rows = []

    def add(group, n, path, title, topic, task, instrument, minutes=None):
        tool = f'T{instrument:02}' if instrument else ''
        rows.append(dict(code=f'{group}{n:02}', group=group, path=path, title=title,
                         topic=topic, task=task, tool=tool,
                         roles=[ROLES[c] for c in AUDIENCES[group][n-1]],
                         minutes=minutes or MINUTES[group]))

    for n, (topic, task, tool) in enumerate(CLUB, 1):
        path = 'club/'+next(HERE.glob(f'{n:02}-*.md')).name
        add('W', n, path, h1(path), topic, task, tool)
    for n, (cell, brief, aim, ref) in enumerate(table('studio/README.md'), 1):
        name, url = link(cell)
        path = 'studio/'+url
        title = next(x.split(' · ', 1)[1] for x in read(path.split('#')[0]).splitlines()
                     if x.startswith('## '+name[:3]+' · '))
        add('S', n, path, title, name.split(' · ')[1], brief+'. '+aim+'.', int(ref[-2:]))
    for n, (cell, chapter, theme) in enumerate(table('cases/README.md'), 1):
        _, url = link(cell)
        path = 'cases/'+url
        country = read(path).splitlines()[2].split(' · ')[-1].replace('; ', ', ')
        add('B', n, path, h1(path), f'Chapter {chapter} · {country}', theme+'.', int(chapter))
    for n, (cell, task, _, ref) in enumerate(table('academy/README.md'), 1):
        name, url = link(cell)
        path = 'academy/'+url
        add('A', n, path, h1(path), name.split(' · ')[1], task+'.', int(ref[1:3]))
    for n, (cell, _, _, _) in enumerate(table('centre/README.md'), 1):
        path = 'centre/'+link(cell)[1]
        add('I', n, path, h1(path), *INTERNATIONAL[n-1])
    add('H', 1, 'studio/capstone.md', h1('studio/capstone.md'), 'Harbour Hall',
        'Allocate courts, pay for bibs and defend the public statement.', 16, 90)
    add('H', 2, 'academy/hearing.md', h1('academy/hearing.md'), 'Meridian Games',
        'Resolve a staffing vote, five eligibility checks and a cash shortfall.', 5, 75)
    return rows, tools


def directory(rows, tools):
    lines = [
        '# Find a sport governance exercise', '',
        '[Club course](README.md) · [Downloadable session planner](Club_finder.html) · '
        '[Textbook and teaching companion](../README.md)', '',
        'Choose a decision, a reader and a record to take away. These 51 cases and two hearings are distinct activities. '
        'The same exercise in a different format counts once. The roles suggest who might benefit. The file itself assigns authority.', '',
        'For a short meeting start with W01 to W04. For two groups use one case each and allow five more minutes to exchange decisions. '
        'Ask each group which fact would reverse the other group’s decision.', '',
        'The 16 editable instruments below are suggestions for further practice. Their specimen rules and settings differ from the cases. '
        'Use the image register in the club course for W03.', '',
        ' · '.join(f'[{name}](#{name.lower().replace(" ", "-")})' for name in GROUPS.values())+
        ' · [All instruments](#all-instruments)', ''
    ]
    notes = {
        'W': 'Four fictional decisions at a volunteer club. Open the second brief at minute 10 and compare answers at minute 17.',
        'S': 'Use the [25-minute group plan](../studio/facilitator.md) or the ten-minute solo variation. These simulations are fictional.',
        'B': 'Start with the public record and distinguish the invented brief. We suggest ten minutes to read, ten to decide and ten to revisit the decision. Read the [facilitator notes](../teaching/facilitator-notes.md) afterwards.',
        'A': 'Seven fictional seminars. The [chair’s guide](../academy/teaching.md) gives the running order and marking examples.',
        'I': 'Distinguish the historical record from the fictional committee brief. Try the [editorial challenge](../centre/challenge.md) and [research clinic](../centre/research.md) for further practice.',
        'H': 'Both exercises use fictional rules. Convene six to twelve people and appoint a clerk to preserve each decision.',
    }
    for group, name in GROUPS.items():
        lines.extend(['## '+name, '', notes[group], '', '| Activity and time | Decision | Suggested readers | Tool |',
                      '|---|---|---|---|'])
        for r in rows:
            if r['group'] != group:
                continue
            tool = r['tool']
            last = f'[{tool}](../{tools[tool][1]})' if tool else '[Image register](records.md#image-register)'
            lines.append(f"| [{r['code']} · {r['title']}](../{r['path']}) · {r['minutes']} min "
                         f"| **{r['topic']}** · {r['task']} | {', '.join(r['roles'])} | {last} |")
        lines.append('')
    lines.extend(['## All instruments', '', '[How to adapt the tools](../tools/README.md) · [Club records](records.md)',
                  '', '| Tool | Editable file | Practical use |', '|---|---|---|'])
    for key, (label, url, use) in tools.items():
        lines.append(f'| {key} | [{label}](../{url}) | {use} |')
    lines.extend(['', '[Return to the first 30 days](README.md) · [Check the directory](checks.md)', ''])
    return '\n'.join(lines)


def clinic_markup(path):
    """Translate only the small, fixed subset used by these four clinics."""
    rendered = []
    for block in read(path).strip().split('\n\n'):
        if block.startswith(('# ', '[Club course]', '[Return to')):
            continue
        if block.startswith('## '):
            rendered.append('<h4>'+escape(block[3:])+'</h4>')
        elif block.startswith('<details>'):
            title = re.fullmatch('<details>\n<summary>([^<>]+)</summary>', block)[1]
            rendered.append('<details><summary>'+escape(title)+'</summary>')
        elif block == '</details>':
            rendered.append(block)
        else:
            body = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', escape(block))
            body = re.sub(r'\[([^\]]+)\]\((https://[^\s)]+)\)', r'<a href="\2">\1</a>', body)
            rendered.append('<p>'+body+'</p>')
    return '\n'.join(rendered)


def finder(rows, tools):
    # The template stays readable. Cards are built from plain data in the browser.
    library = dict(base=BASE, groups=GROUPS, roles=list(ROLES.values()), rows=rows, tools=tools)
    dataset = json.dumps(library, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    clinics = '\n'.join(f'<section id="{r["code"]}" class="brief" aria-label="Week {n}">'
                        f'<p class="tag">Week {n} · 25 minutes · Fictional exercise</p>'
                        f'<h3>{escape(r["title"])}</h3>{clinic_markup(r["path"])}'
                        '<p><a href="#top">Return to the finder</a></p></section>'
                        for n, r in enumerate(rows[:4], 1))
    return read('club/finder.template').replace('@@DATA@@', dataset).replace('@@CLINICS@@', clinics)


def outputs():
    rows, tools = catalogue()
    return {'directory.md': directory(rows, tools), 'Club_finder.html': finder(rows, tools)}


if __name__ == '__main__':
    for filename, content in outputs().items():
        (HERE/filename).write_bytes(content.encode('utf-8'))
        print(f'Wrote {filename}')
