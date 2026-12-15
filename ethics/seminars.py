"""Check the six fictional academy files with Python 3.10 or later.

From the repository root run python3 -BI ethics/seminars.py.
Predict the result of each changed fact first. The rules below are the
invented rules of the exercises. Arithmetic cannot settle the ethical choice.
"""
from datetime import time
from itertools import product


def check(condition, issue):
    if not condition:
        raise ValueError(issue)


def gifts():
    def eligible(*certified_recipients):
        # A forwarded copy certifies no additional recipient.
        return 9 - len(set(certified_recipients))

    first = eligible('A')
    revised = eligible('A', 'B')
    check(first == 8 and revised == 7, 'E01 count')
    check(eligible('A', 'A') == first, 'E01 duplicate report')
    check(revised < 8 <= first, 'E01 quorum')
    print('E01  Eight eligible delegates give the chair a choice. Seven require')
    print('     postponement at 900 credits. Two copies of one offer leave eight.')
    print('     Neither count establishes who authorised the offer.')


def panel():
    # The first two selectors have no coaching ties or specialist certificate.
    def ready(third_present, certified, coached_in_past_year):
        voters = 2 + int(third_present and not coached_in_past_year)
        return voters == 3 and certified

    check(not ready(False, False, False), 'E02 two selectors')
    check(not ready(True, False, False), 'E02 missing certificate')
    check(not ready(True, True, True), 'E02 current coach')
    for months, permitted in [(11, False), (13, True)]:
        check(ready(True, True, months < 12) == permitted, 'E02 local lesson')
    check(ready(True, True, False), 'E02 eligible visitor')
    visits = [(180 - fee) // 60 for fee in (0, 180)]
    check(visits == [3, 0], 'E02 visits')
    print('E02  A lesson 11 months ago excludes the local reserve. A single')
    print('     lesson 13 months ago clears this rule. The certified visitor')
    print('     restores the panel of three at the cost of all three visits.')


def athletes():
    # A roster uses one person per simultaneous stand. Assume everyone in
    # the willing count has freely accepted the specified fee in private.
    def rosters(willing):
        result = {}
        for runners, workers in product(range(willing + 1), range(3)):
            stands = runners + workers
            if stands not in (2, 3):
                continue
            for fee in ((0, 60) if runners else (0,)):
                cost = runners * fee + workers * 90
                if cost <= 180:
                    income = {2: 320, 3: 540}[stands]
                    vouchers, left = divmod(income - cost, 20)
                    check(vouchers <= 30, 'E03 applicant count')
                    result[runners, workers, fee] = (cost, vouchers, left)
        return result

    initial = rosters(3)
    check(initial[3, 0, 60] == (180, 18, 0), 'E03 all paid if willing')
    check(initial[3, 0, 0] == (0, 27, 0), 'E03 all volunteers if willing')
    # The threat voids the old replies. Only the fresh choices count.
    agency_only = {(0, 2, 0): (180, 7, 0)}
    check(rosters(1) == {
        **agency_only,
        (1, 1, 60): (150, 8, 10),
        (1, 1, 0): (90, 11, 10),
        (1, 2, 0): (180, 18, 0),
    }, 'E03 revised rosters')
    check(rosters(0) == agency_only, 'E03 all decline')
    print('E03  If all three freely agreed, fees would leave 18 vouchers.')
    print('     Unpaid shifts would leave 27. Only one runner freely agrees.')
    print('     Runners / agency workers / runner fee / cost / vouchers / spare')
    for roster, totals in sorted(rosters(1).items()):
        print('     ' + ' / '.join(map(str, roster + totals)))
    print('     One paid runner and two workers cost 240, above 180. If all')
    print('     decline, two workers leave seven vouchers. Cancellation is free.')
    print('     Every runner is still owed the separate 200-credit stipend.')


def speaking():
    def ranked(has_slip):
        matches = {'B': 16, 'C': 15}
        if has_slip:
            matches['A'] = 18
        return sorted(matches, key=matches.get, reverse=True)

    def can_buy(price, when, league_error):
        return league_error and price <= 100 and when <= time(12, 45)

    check(ranked(False)[:2] == ['B', 'C'], 'E04 provisional places')
    check(time(11, 15) < time(12) and ranked(True) == ['A', 'B', 'C'],
          'E04 dated slip in time')
    check(can_buy(100, time(12, 30), True), 'E04 authorised purchase')
    check(not can_buy(101, time(12, 30), True), 'E04 above limit')
    check(not can_buy(100, time(12, 46), True), 'E04 expired')
    check(not can_buy(100, time(12, 30), False), 'E04 no finding of error')
    check(100 - 60 == 40 and 100 + 60 > 100, 'E04 alternative remedies')
    print('E04  B and C lead until the slip qualifies A. A and B now lead.')
    print('     With a league error, buy a third place for 100 or refund 60')
    print('     and keep 40. At 101 the purchase fails. Motive remains open.')


def autonomy():
    def allocations(grant, veto=False):
        # Compare plans that use every reserve block, for a Sunday or a visit.
        # Each tuple gives city places followed by village visits.
        if veto:
            return []
        return [(10 * ((grant + extra) // 300), (600 - extra) // 300)
                for extra in (0, 300, 600) if grant + extra <= 1800]

    check(allocations(0) == [(0, 2), (10, 1), (20, 0)], 'E05 no grant')
    check(not allocations(1800, veto=True), 'E05 election veto')
    check(allocations(1200) == [(40, 2), (50, 1), (60, 0)], 'E05 scrutiny')
    check(allocations(1800) == [(60, 2)], 'E05 receipt only')
    print('E05  A veto rules out the larger grant. With 1,200 credits and')
    print('     the full reserve, city places / village visits can be 40 / 2,')
    print('     50 / 1 or 60 / 0. Receipt alone permits 60 / 2 with 1,800.')


def repair():
    heats, final = set('ABCE'), set('ABCD')
    check(len(heats | final) == 5 and heats - final == {'E'}, 'E06 roll')

    def plans(budget, permissions):
        displays = {'cancel': 0, 'team': 40}
        if permissions == 5:
            displays['named'] = 120
        reviews = {'prompt': 7 * 12, 'volunteer': 0}
        return {(d, r): budget - cost - fee for d, cost in displays.items()
                for r, fee in reviews.items() if cost + fee <= budget}

    check(plans(120, 4) == {('cancel', 'prompt'): 36, ('cancel', 'volunteer'): 120,
                            ('team', 'volunteer'): 80}, 'E06 four permissions')
    check(('team', 'prompt') not in plans(123, 4), 'E06 one short')
    check(plans(124, 4)['team', 'prompt'] == 0, 'E06 four more credits')
    check(('named', 'volunteer') not in plans(124, 4), 'E06 naming still barred')
    check(plans(120, 5)['named', 'volunteer'] == 0, 'E06 permission variation')
    print('E06  Five swimmers belong on the roll. Seven checks cost 84 and')
    print('     leave 36. The team display and prompt checks together need 124.')
    print('     More money cannot supply a missing permission.')


def main():
    print('Fictional seminar rules only. Which choices still need reasons?')
    for exercise in (gifts, panel, athletes, speaking, autonomy, repair):
        exercise()


if __name__ == '__main__':
    main()
