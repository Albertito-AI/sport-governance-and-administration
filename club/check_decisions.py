"""Rehearse the four fictional Harbour Rovers decisions with Python 3.10+.

Run from the repository root with python3 -BI club/check_decisions.py.
Predict the effect of each change before comparing the model results.
These checks cover the exercise rules. They cannot authenticate a document.
"""
from datetime import time
from itertools import product


def check(condition, issue):
    if not condition:
        raise ValueError(issue)


def handover():
    def fits(minutes, places):
        return minutes >= 90 and places >= 18

    def west(*, fee=10, hold=time(12, 29), request=time(13, 15), approved=True,
             accept=time(13, 59), filed=True, notify=time(14, 15)):
        # One possible route after East confirms there was no booking at 13.00.
        # The chair acts. Written approval, if granted, arrives at 13.30.
        authority = 75 + fee <= 80 or (
            request <= time(13, 15) and approved and time(13, 30) < accept)
        return (hold < time(12, 30) and time(13) <= accept < time(14)
                and authority and filed and accept <= notify <= time(14, 15))

    check(not fits(60, 18) and not fits(90, 17) and fits(90, 18), 'Hall fit')
    check(west() and not west(approved=False), 'West needs written approval')
    check(west(fee=0, approved=False) and west(fee=5, approved=False)
          and not west(fee=6, approved=False), 'Chair limit including fees')
    for change in (dict(hold=time(12, 30)), dict(request=time(13, 16)),
                   dict(accept=time(13, 29)), dict(accept=time(14)),
                   dict(filed=False), dict(notify=time(14, 16))):
        check(not west(**change), f'West booking announcement blocked by {change}')
    print('1. East is 30 minutes short. West costs 85 credits. Hold before 12.30,')
    print('   file the request by 13.15 and accept before 14.00')
    print('   only if authorised. File confirmation before announcing by 14.15.')
    print('   A waived fee brings West to 75, within the chair’s 80-credit limit.')


def grant():
    def support(gifts, hours=22, cash=280):
        # One supplier statement values K8. The sponsorship list repeats its
        # reference. The statement counts only the packs given outright.
        signed_values = {'K8': gifts * 20}
        references = ['K8', 'K8']
        kit = sum(signed_values[ref] for ref in set(references))
        return cash + min(hours * 10, 160) + kit

    def places(amount):
        return 24 if amount >= 600 else 20 if amount >= 500 else 0

    def can_file(at, sent=False):
        return time(15, 15) <= at <= time(16) and not sent

    check(not can_file(time(15, 10)) and can_file(time(15, 15))
          and can_file(time(16)) and not can_file(time(16, 1))
          and not can_file(time(15, 45), sent=True), 'Single submission window')
    check(support(8) == 600 and support(4) == 520, 'K8 correction')
    check(support(4, 30) == support(4, 16) == 520, 'Coaching cap')
    check([support(4, h) for h in (13, 14, 15)] == [490, 500, 510], 'Rota')
    check([places(n) for n in (499, 500, 599, 600)] == [0, 20, 20, 24], 'Packages')
    check(places(support(4, cash=359)) == 20 and places(support(4, cash=360)) == 24,
          'Extra cash needs a new minute')
    print('2. Count K8 once. The 15.10 correction precedes the 15.15 opening.')
    print('   Support falls from 600 to 520. Apply for 20 places by 16.00 unless')
    print('   another 80 is approved and documented. With 13 hours, 490 falls')
    print('   short of both packages. A fourteenth hour restores 20 places.')


def images():
    people = {'A': (1, 2), 'B': (2, 3), 'C': ()}
    rights = {1: {'print'}, 2: {'print', 'web'}, 3: {'web'}}

    def editions():
        allowed = {}
        for picture, volunteers in people.items():
            channels = {'print', 'web'}  # Photographer's permission
            for volunteer in volunteers:
                channels &= rights[volunteer]
            allowed[picture] = channels
        return tuple(''.join(p for p in people if channel in allowed[p])
                     for channel in ('print', 'web'))

    check(editions() == ('AC', 'BC'), 'Original print and web choices')
    rights[2].remove('web')
    check(editions() == ('AC', 'C'), 'Web withdrawal')
    rights[2].remove('print')
    check(editions() == ('C', 'C'), 'Both uses withdrawn')
    print('3. Start with A or C in print and B or C online. B never fits print.')
    print('   At 14.35 take B offline. Only C can replace it there. If the second')
    print('   volunteer also withdraws print permission, use C in both editions.')


def returns():
    print('4. The 80% headline uses 24 of 30 known outcomes. Count each of the')
    print('   40 starters once. A second group needs at least 28 verified returns.')
    # Try both outcomes for each unknown. The patterns carry no probabilities.
    for stage, yes, no, missing, expected in (
        ('First file', 24, 6, 10, (24, 34, False)),
        ('Checked sheets', 28, 9, 3, (28, 31, True)),
        ('First visit on day 29', 27, 10, 3, (27, 30, False)),
    ):
        check(yes + no + missing == 40, stage)
        counts = [yes + sum(bits) for bits in product((0, 1), repeat=missing)]
        low, high = min(counts), max(counts)
        proven = low * 100 >= 70 * 40
        check((low, high, proven) == expected, stage)
        group = 'second group' if proven else 'existing group'
        print(f'   {stage} ({len(counts):,} patterns) gives {low} to {high} returns')
        print(f'   ({100*low/40:g}% to {100*high/40:g}%). Hour goes to the {group}.')


def main():
    handover()
    grant()
    images()
    returns()


if __name__ == '__main__':
    main()
