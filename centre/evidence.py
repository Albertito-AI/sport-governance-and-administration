"""Reconstruct two published schedules. Python 3.10+ and standard library only.
Use --write for an intentional refresh. Other commands do not write files.
"""
import argparse
import csv
import io
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'


def read(name):
    with (DATA / name).open(encoding='utf-8', newline='') as fp:
        return list(csv.DictReader(fp))


def table(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue()


def margins():
    first, last = read('ballot.csv')
    if (first['round'], last['round']) != ('first', 'final') or int(last['ireland']):
        raise ValueError('Expected two rounds and Ireland out of the final')
    keys = ('france', 'south_africa', 'ireland')
    return tuple(int(first[k]) for k in keys), tuple(int(last[k]) for k in keys[:2])


def tables(first, final):
    """Return all 3 by 2 cell counts, in row-major order, and finalist switches."""
    f, s, i = first
    target, other = final
    if min(*first, *final) < 0 or f+s+i != target+other:
        raise ValueError('Both rounds must contain the same total with nonnegative entries')
    for ff in range(f+1):
        for sf in range(s+1):
            inf = target - ff - sf
            if 0 <= inf <= i:
                yield (ff, f-ff, sf, s-sf, inf, i-inf, f-ff+sf)


def distributions():
    rows = []
    for x in read('schedule.csv'):
        n, a, p = (int(x[k]) for k in ('teams', 'association_usd', 'player_usd'))
        if min(n, a, p) <= 0:
            raise ValueError('Expected positive amounts and counts')
        squad = 23 * p
        share = Fraction(squad, a+squad)
        rows.append((x['finish'], n, p, a, squad, n*a, n*squad, share))
    return rows


def pct(r):
    return f'{100*float(r):.2f}%'


def plot(title, sub, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 {height}" width="980" height="{height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(sub)}</desc>',
            '<rect width="100%" height="100%" fill="#f8f7f1"/>',
            '<g font-family="DejaVu Sans, sans-serif" font-size="17" fill="#153548">',
            '<text x="32" y="39" font-size="14" letter-spacing="2" fill="#006655" font-weight="bold">INTERNATIONAL SPORTS GOVERNANCE</text>',
            f'<text x="32" y="84" font-size="30" font-weight="bold">{escape(title)}</text>',
            f'<text x="32" y="118" font-size="17">{escape(sub)}</text>']


def label(x, y, text, anchor='start', size=17, colour='#153548'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{colour}">{escape(str(text))}</text>'


def box(x, y, width, height, colour):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="3" fill="{colour}"/>'


def finish_plot(lines, y, note):
    return '\n'.join(lines + [label(32, y, note, size=15), '</g></svg>', ''])


def plot_vote(all_rows):
    svg = plot('How many votes for Ireland could go to France?',
               'Each dark block marks a possible count under the stated limit on switches between the finalists.', 598)
    svg += [label(32, 166, 'Switch limit'), label(944, 166, 'Tables', 'end')]
    for k in range(9):
        svg.append(label(245+k*68, 166, k, 'middle'))
    for j, cap in enumerate([0, 1, 2, 3, 4, 5, 6, None]):
        choices = [r[4] for r in all_rows if cap is None or r[-1] <= cap]
        y = 185+43*j
        svg.append(label(32, y+22, 'Unrestricted' if cap is None else f'At most {cap}'))
        for k in range(9):
            svg.append(box(221+k*68, y, 48, 30, '#006655' if k in choices else '#dfe5e2'))
        svg.append(label(944, y+22, len(choices), 'end'))
    svg.append(label(32, 550, 'A limit of six opens the full range. Removing the limit permits more tables for those same counts.'))
    return finish_plot(svg, 579, 'World Rugby, 15 November 2017. Integer voting units with no bloc constraints. The limits are hypothetical.')


def plot_prize(rows):
    svg = plot('A larger award can carry a smaller share',
               'Women’s World Cup 2023 · Announced allocation per player and squad share of each combined award.', 575)
    svg += [label(32, 168, 'Finish'), label(227, 168, 'US dollars per player'), label(595, 168, 'Share for all 23 players')]
    for j, (name, _, player, *rest) in enumerate(rows):
        share = rest[-1]
        y = 190+j*46
        if j == 4:
            svg.append(box(20, y-10, 934, 42, '#f6e8d9'))
        svg += [label(32, y+17, name), box(227, y, 241, 21, '#dfe5e2'),
                box(227, y, round(241*player/270000, 2), 21, '#1c526b'),
                label(557, y+17, f'{player:,}', 'end'),
                box(595, y, 247, 21, '#dfe5e2'),
                box(595, y, round(float(247*share), 2), 21, '#006655'),
                label(938, y+17, pct(share), 'end')]
    svg += [label(227, 523, '0 to 270,000', size=15), label(595, 523, '0 to 100%', size=15)]
    return finish_plot(svg, 556, 'FIFA, 8 June 2023. Combined award = association allocation + squad allocation. Excludes other funds.')


def outputs():
    votes = list(tables(*margins()))
    pool = distributions()
    return {
        'transfers.csv': table(['F_to_F','F_to_S','S_to_F','S_to_S','I_to_F','I_to_S','switches'], votes),
        'shares.csv': table(['finish','teams','per_player_usd','per_association_usd','per_squad_usd',
                             'all_associations_usd','all_squads_usd','exact_share','share_percent'],
                            [r[:-1]+(str(r[-1]),pct(r[-1])) for r in pool]),
        'transfers.svg': plot_vote(votes),
        'shares.svg': plot_prize(pool)
    }


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='replace the four generated outputs')
    parser.add_argument('--cap', type=int, choices=range(32), help='maximum switches between finalists')
    parser.add_argument('--ireland', type=int, choices=range(9), help='Ireland-to-France count to test')
    args = parser.parse_args()
    for name, data in outputs().items():
        p = DATA / name
        if args.write:
            p.write_bytes(data.encode('utf-8'))
        elif p.read_bytes() != data.encode('utf-8'):
            raise SystemExit(f'Difference in {name}. Inspect sources and calculations.')
    votes = [r for r in tables(*margins()) if (args.cap is None or r[-1] <= args.cap)
             and (args.ireland is None or r[4] == args.ireland)]
    print('Compatible tables:', len(votes))
    if votes:
        print('Possible Ireland to France counts:', sorted({r[4] for r in votes}))
        print('One example. Each row goes to France, South Africa respectively.')
        for label_, k in [('France',0),('South Africa',2),('Ireland',4)]:
            print(label_, votes[0][k:k+2])
    pool = distributions()
    a, p = sum(r[5] for r in pool), sum(r[6] for r in pool)
    print(f'Scheduled USD {a:,} for associations and {p:,} for squads. Combined USD {a+p:,}.')
    peak = max(pool, key=lambda r:r[-1])
    print('Highest player share:', peak[0], pct(peak[-1]))


if __name__ == '__main__':
    run()
