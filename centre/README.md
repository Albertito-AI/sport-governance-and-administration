# International Sports Governance

**Research and teaching centre · Albert Tan Sin Hon, programme director · 15 December 2026**

France won six more votes in a final ballot. Did six votes come from the eliminated bid? A player on a World Cup winning team had the largest scheduled award. Did the champions’ squad have the largest share?

[Try the 20-minute editorial exercise](challenge.md) before reading the [two research studies](studies.md). Every answer can be challenged with a calculation or a public document.

## Six cases, five hours

Each file starts with a real event and two sources. A separate, fictional committee then has to make a decision. Record the first order before opening the changed evidence at minute 20. Compare the reasons at minute 35. All six files work on GitHub without downloads.

| File | Historical question | Committee exercise | Further study |
|---|---|---|---|
| [01 · Olympic governance](01-programme.md) | When was cricket approved for Los Angeles 2028? | Decide whether to book two seasons on one resolution | [Delegation and spending powers](../tools/README.md) |
| [02 · Federation politics](02-federation.md) | Who delivered the votes for the 2023 Rugby World Cup host? | Challenge a claim about secret votes | [When is a vote decisive?](../academy/03-athletes.md) |
| [03 · Sports diplomacy](03-diplomacy.md) | What channel existed before the 1971 table tennis invitation? | Decide whether a return visit meets a grant condition | [Social cohesion and causal claims](../cases/12-football-and-social-cohesion.md) |
| [04 · Disciplinary justice](04-justice.md) | What did Pechstein’s public-hearing finding settle? | Preserve public access while masking private details | [Reviewing a disputed result](../studio/competition.md) |
| [05 · Institutional corruption](05-recovery.md) | How far can we trace money recovered in the FIFA proceedings? | Reconcile a refund and a duplicate invoice | [Payment and integrity inquiries](../academy/02-integrity.md) |
| [06 · Political economy](06-prizes.md) | Who had the highest player share at the 2023 Women’s World Cup? | Negotiate a prize split subject to a funding undertaking | [The public cost of hosting](../academy/05-host.md) |

## Teach a class or run a club evening

- [International_Sports_Governance.pdf](International_Sports_Governance.pdf) contains all six cases, a chair’s guide and two worksheets. Share the link so each reader can download a personal copy. Check the [rights notice](../RIGHTS.md) before distributing copies to a group. Print single-sided. Readers use page 3, 5, 7, 9, 11 or 13 as appropriate. The chair holds the following even page. Use pages 15 and 16 for the committee and research records.
- [Would you publish it?](challenge.md) gives two teams six sentences to defend, correct or hold back. A reader working alone can reveal each answer separately.
- [Research design clinic](research.md) turns one file into a 60-minute investigation with two readers and a ten-point marking guide. Use a fresh [evidence record](record.md) for each claim. The complete course including the editorial exercise and clinic takes six hours and 20 minutes before breaks.
- For a shorter session combine the 20-minute exercise with any one case. Let a reader take a role orally or in writing and make the changed file available in the same accessible format. No exercise requires personal disclosure.

## Reproduce the research

The [research note](studies.md) explains why the published host-vote totals fit 105 different aggregate tables under the stated assumptions. It also shows how third place can carry a larger squad share than first. Each chart is accompanied by text, numerical results, public sources and downloadable data.

| Study | Inputs | Outputs |
|---|---|---|
| Vote transfers | [Two rounds](data/ballot.csv) | [105 compatible tables](data/transfers.csv) · [Effect of a switch limit](data/transfers.svg) |
| Prize distribution | [Seven finishing bands](data/schedule.csv) | [Allocations and exact fractions](data/shares.csv) · [Award and share](data/shares.svg) |

Use [the calculation](evidence.py) and [verification tests](verify.py) with Python 3.10 or later. Run them from the repository root. No external packages are required.

~~~sh
python3 -BI centre/evidence.py
python3 -BI centre/verify.py
~~~

[What was checked](checks.md) · [Teaching academy](../academy/README.md) · [The Decision Room](../studio/README.md) · [Original case collection](../cases/README.md) · [Textbook](../README.md)

**Scope and credit.** This centre is a collection in the book repository. The public records, calculated results, hypothetical models and fictional exercises serve different purposes. The cited institutions have no implied role in, or endorsement of, the programme. OpenAI Codex assisted with research, drafting, calculations, teaching design and checks. Internal replication is complete. Independent peer review and classroom evaluation remain outstanding. The published book, its edition and rights notice are unchanged.
