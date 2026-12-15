# What can a reader verify?

[Academy](README.md) · [Decision and dissent](record.md) · [Board hearing](hearing.md)

The exercises use invented powers, institutions and figures. Their conclusions depend on those assumptions. A committee should be able to reproduce a calculation and still reject the proposed response on reasoned ethical grounds.

## Read the sources alongside the cases

The six institutional readings and three seminar readings were opened and checked on 15 December 2026. Each seminar ends with a direct link and pinpoint. The [facilitator guide](teaching.md) gives the locations for the three ethical arguments. These sources are comparisons. None establishes the events in the exercises.

| File | Check the passage | Challenge an inference |
|---|---|---|
| [E01](01-gifts.md) | United Kingdom, Bribery Act 2010, section 1(2) and (4), text as enacted | An offer to benefit somebody else can matter. What evidence would establish improper intention or the identity of the sender? |
| [E02](02-panel.md) | Climbing New Zealand, Conflicts of Interest Policy, November 2026, page 6, sections 8.2 and 8.3 | A limited contribution to discussion can be permitted. Who controls the question, and who decides? |
| [E03](03-athletes.md) | International Labour Organization, Volunteer work measurement guide, printed page 4, tenth page of the PDF | A statistical definition can help identify pressure. It cannot decide an individual’s contractual or employment status. |
| [E04](04-speaking.md) | City of Edinburgh Council, Whistleblowing investigation guide, question 10 | A lost training opportunity can be a detriment. Which facts, if any, would establish the reason for the loss? |
| [E05](05-autonomy.md) | Council of Europe, Revised European Sports Charter, articles 3(1) and 4(3) | Compare public responsibility with the power to choose leaders. Read the fictional association’s rules before deciding who can sign. |
| [E06](06-repair.md) | Public Service Ombudsman, Principles for remedy, Putting things right, opening and list of remedies | Guidance for public bodies raises a question about other affected people. How far should a volunteer league search? |

## Reproduce the work

From the repository root use Python 3.10 or later and Node 18 or later. There are no package downloads. The scripts make no external requests.

~~~sh
python3 -BI ethics/verify.py
node ethics/test_hearing.cjs
~~~

The [seminar models](seminars.py) run separately with `python3 -BI ethics/seminars.py`. Check the initial and revised options. For example, after the private warning in E03 the one willing runner and two agency workers allow four staffing arrangements within the limit, plus cancellation. Those arrangements fund seven, eight, eleven or eighteen vouchers. The comparison between eight and eighteen in the seminar depends on the respective staffing plans. It is not a general estimate of the value of volunteer work.

The [Python check](verify.py) verifies the source and print hashes, the structure of all six seminars, the local links and the hearing totals. It inventories external addresses without testing their future availability. The [browser exercise](Who_gets_the_floor.html) and its [controller test](test_hearing.cjs) use separate ways to calculate costs. One adds the costs of those in the hall and on screen. The other subtracts travel savings from the cost of full attendance.

Eight people each have two possible modes. The exercise checks all 256 assignments at each of three stages, including choices barred by the rules. The link capacity, willingness, district and budget tests leave seven plans initially, four after B withdraws and three after the one-credit rise. Of these, three, one and zero respectively retain the clinic. The counts describe possible arrangements. They say nothing about the probability of a person being heard.

The [workbook](Sports_Ethics_Academy.pdf) was checked against the six Markdown texts. All 16 pages were reviewed, with 16 bookmarks, 62 internal destinations and six external readings. A test copy retained all 16 field values after filling, saving and reopening. The [manifest](print.sha256) identifies the reviewed files. After a substantive edit, reconcile print and text, test the fields again and update the manifest.

## What remains open

The controller test uses simulated controls, including a print request. Screen layout, actual printing and assistive technology need device testing. Independent scholarly review and observation of learners remain outstanding. The scoring examples illustrate how to apply a proposed teaching rubric. There has been no study of scoring consistency or learning outcomes.

[Return to the facilitator guide](teaching.md)
