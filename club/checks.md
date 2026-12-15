# How to challenge this course

[Course](README.md) · [Day 30 review](review.md) · [Directory](directory.md)

These are checks of a teaching design. No volunteer club has been used as a case subject. A reference supports the point indicated below. The club’s rules, people, prices and deadlines were devised for discussion.

## Public readings checked on 15 December 2026

| Reading and location | What it helps us check | What the exercise adds |
|---|---|---|
| [Australian Football League, Volunteer Recruitment Tips](https://play.afl/clubhelp/resources/volunteer-recruitment-tips), section 5, Essential Documents for Succession Planning | Keeping records together and preparing handover notes | The three-minute test, fee limit and division of power |
| [Sport and Recreation Victoria, In-kind and voluntary support form](https://sport.vic.gov.au/resources/in-kind-and-voluntary-support-form), valuation section | Identifying who supplies each contribution and how it is valued | The match, 160-credit cap and treatment of loans belong to this fictional grant |
| [Data Protection Commission, Ireland, Taking Photos and Videos](https://www.dataprotection.ie/sites/default/files/uploads/2025-12/Sports-TakingPhotosandVideos.pdf), page 1, Six legal bases and Relying on consent? | Publication locations and withdrawal where consent is used | The club requires permission from every recognisable adult for each edition in this issue. The exercise does not determine the legal basis for a real publication |
| [Sport England, Evaluation Framework](https://evaluationframework.sportengland.org/implementation-phase/develop-implement-measurement-tools/), step 5, sections 3 and 5 | Planning when to follow up and how to report retention | The 28-day rule, the 70% threshold and the calculation for missing records |

## Four ways to challenge an answer

1. **Move a deadline by a minute.** The West hold must be requested before 12.30. The urgent request can arrive at 13.15. Check how the model treats each boundary. The model follows one route involving the free hold.
2. **Remove the duplicated K8 entry.** Eligible support should stay the same. Now change a gift into a loan and follow the amount from the supplier statement to the application.
3. **Test one channel at a time.** Begin with both uses authorised by the photographer. Intersect the permissions of the adults pictured. Repeat after each withdrawal. The calculation cannot verify that an editor corrects a live copy.
4. **Give every unknown outcome both possible values.** Ten unresolved records allow 1,024 yes-or-no patterns. The revised and day-29 examples have eight each. The lowest and highest numbers are attainable counts. A probability, a finding about long-term membership or an explanation of why people returned would need more evidence.

## Reproduce the checks

Use Python 3.10 or later and Node 18 or later from the repository root. No additional packages or online requests are required.

~~~sh
python3 -BI club/verify.py
node club/test_finder.cjs
~~~

The [decision models](check_decisions.py) also run on their own. The [verifier](verify.py) checks links to local files and headings, opens the 16 office packages, reconciles source and workbook hashes and regenerates the [directory](directory.md) and [case finder](Club_finder.html) in memory. It compares the live reading addresses recorded in the four clinics with the ones embedded in the HTML. It cannot detect a later change on an external site.

The [controller test](test_finder.cjs) uses simulated controls to exercise 392 combinations of reader, collection and duration, all 53 activity codes and all 1,378 distinct pairs. It checks the added five minutes, the two-item limit, filtering, reset and the print command. Browser layout, actual printer output and assistive technology need separate checks.

The workbook was reviewed page by page. Its 70 internal links and four source links were checked. A test copy retained all 35 entries after filling, saving and reopening. Readers vary. Test a short entry on your own device. The [manifest](print.sha256) identifies the reviewed PDF and its four source files. A matching hash establishes file identity only.

## Revise without losing the record

After an intentional change to the case catalogue or [template](finder.template), run `python3 -BI club/build.py`. Review both generated files and rerun the checks. The [builder](build.py) pins earlier materials to the repository revision checked for this course. If those materials change, verify their new revision before updating that reference. Reconcile a changed club exercise with the print edition before replacing its hashes. Keep any record of real people outside the repository.

An internal reading and repeatable calculations cannot show that the course improves decisions. A useful next test would give a new reader a different file a week later, record what they could do without prompting and report how many readers were absent. A small group’s performance would describe that exercise in that setting.

[Back to the club](README.md)
