"""Validate the offline case file and its three GitHub reading editions."""
import json
import re
import sys
from pathlib import Path
from html.parser import HTMLParser
from itertools import combinations

HERE = Path(__file__).resolve().parent
TRACKS = ['Running a club', 'Running a competition', 'Serving a community']
FILES = ['club.md', 'competition.md', 'community.md']
TEXT = 'id title level theme sport aim brief mandate change minute dissent transfer answer'.split()
PAIRS = ['voices', 'first', 'second']


def require(test, label):
    if not test:
        raise ValueError(label)


class Inspect(HTMLParser):
    def handle_starttag(self, tag, attrs):
        require(tag not in {'iframe', 'form', 'img', 'object', 'embed', 'link'}, tag)
        require(not any(key in {'src','href','srcset'} for key, value in attrs), tag)


def read():
    html = (HERE/'Decision_Room.html').read_text(encoding='utf-8')
    Inspect().feed(html)
    blocks = re.findall(r'<script type="application/json" id="cases">(.+?)</script>', html, re.S)
    require(len(blocks)==1, 'Expected one data block')
    return json.loads(blocks[0])


def validate(cases):
    require(len(cases)==12,'Case count')
    for i, obj in enumerate(cases, 1):
        require(set(obj)==set(TEXT+PAIRS) and obj['id']==f'S{i:02d}', i)
        strings = [obj[key] for key in TEXT]
        for key in PAIRS:
            items = obj[key]
            require(len(items)==3 and all(isinstance(p,list) and len(p)==2 for p in items),key)
            require(len({p[0] for p in items})==3,'Duplicate choice or role')
            strings.extend(x for p in items for x in p)
        for s in strings:
            require(isinstance(s,str) and s.strip() and not any(k in s for k in '<>|\n'),i)
    require(len({c['title'] for c in cases})==12,'Duplicate title')


def short_rotas(morning_stewards=0, afternoon_scorers=0):
    """Count volunteer sets per shift after dropping the plate in S03."""
    volunteers = set(range(12))
    friday = {0, 1, 2}
    trained = friday | {3}
    # Friday helpers can work just one more shift. Count each pair of
    # on-duty sets once, irrespective of how the desks are assigned.
    total = 0
    for am in combinations(volunteers, 12 - morning_stewards):
        if len(trained.intersection(am)) < 2:
            continue
        available = volunteers - friday.intersection(am)
        for pm in combinations(available, 9 - afternoon_scorers):
            if len(trained.intersection(pm)) + afternoon_scorers >= 2:
                total += 1
    return total


def check_s03(case):
    counts = (short_rotas(), short_rotas(afternoon_scorers=1), short_rotas(morning_stewards=1))
    require(counts == (0, 8, 24), f'S03 rota counts changed: {counts}')
    option, feedback = case['second'][1]
    require('hire an afternoon scorer' in option and '4,000 shillings' in feedback,
            'S03 round 2B must provide and cost the second afternoon scorer')
    print('S03 shortened tournament: 0 unaided rotas, 8 with a paid afternoon scorer, '
          '24 with a paid morning steward.')


def detail(title, body):
    return f'<details>\n<summary>{title}</summary>\n\n{body}\n\n</details>'


def edition(track, cases):
    s = ['# '+TRACKS[track], '[The Decision Room](README.md) · [Session plans](facilitator.md) · [Decision sheet](record.md) · [Readings](sources.md)',
         'All situations and mandates are fictional. Work with a chair and three voices or take each role yourself. Open one card at a time. Record each choice before reading its consequence. A different response is welcome if you can defend it.']
    for v in cases:
        s.extend(['## '+v['id']+' · '+v['title'], '**'+v['sport']+' · '+v['theme']+'**',
                  v['aim'],v['brief'],'**Your authority.** '+v['mandate']])
        for role, brief in v['voices']:
            s.append(detail('Role card · '+role,brief))
        for key in ['first','second']:
            advanced = key=='second'
            seq = ['**The circumstances change.** '+v['change']] if advanced else []
            seq.extend(f'**{a}.** {pair[0]}' for a,pair in zip('ABC',v[key]))
            if advanced:
                s.append(detail('Round 2 · Open after your first decision','\n\n'.join(seq)))
            else:
                s.extend(['**Round 1.** Choose and identify the risk you accept.']+seq)
            for a,pair in zip('ABC',v[key]):
                s.append(detail('Round '+('2' if advanced else '1')+' · Consequence of '+a,pair[1]))
        s.append('Write your minute before opening the comparison. Include the named role, evidence, deadline, dissent and remedy.')
        s.append(detail('One defensible minute and an objection',v['minute']+'\n\n**Dissent.** '+v['dissent']))
        s.extend(['**Try a different assumption.** '+v['transfer'],detail('Worked answer',v['answer'])])
    s.append('[Choose another session](README.md)')
    return '\n\n'.join(s)+'\n'


if __name__ == '__main__':
    cases = read()
    validate(cases)
    check_s03(cases[2])
    for t, file in enumerate(FILES):
        expected = edition(t,cases[4*t:4*t+4])
        if sys.argv[1:]==['--render']:
            (HERE/file).write_text(expected, encoding='utf-8')
        else:
            require(not sys.argv[1:], 'Use --render only for intentional updates')
            require((HERE/file).read_text(encoding='utf-8')==expected, file)
    print('12 cases, 36 roles and 72 consequences match the three reading editions.')
