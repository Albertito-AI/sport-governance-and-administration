# How to check this collection

[Centre](README.md) · Working record · 15 December 2026

## Public evidence

The six cases give twelve links to the documents on which their public sections rely. Each file identifies the body, date or edition, and the particular text to check. Three further sources in the [research note](studies.md) give a method, the squad sizes and a survey with a different income definition. The external records were opened and the relevant passages checked on 15 December 2026. Institutional pages may change after that date.

| File | What to inspect | What remains open |
|---|---|---|
| [01](01-programme.md) | The federation’s description before the vote and the edition specified by the Olympic decision | Inclusion in later editions |
| [02](02-federation.md) | The two rounds in the 2017 notice, also linked through the date in the 2021 page | Any actual movement or motive of a particular voter |
| [03](03-diplomacy.md) | Dates of exchanges, dates of the records and the editors’ notes | The causal contribution of the sports visit |
| [04](04-justice.md) | The judgment’s reasoning and separate operative votes, then the later arbitration rules and their transition provision | The outcome of a hypothetical public hearing |
| [05](05-recovery.md) | The first approval within a larger sum and the later reference to money already remitted | The amount actually spent on identified projects by a cut-off |
| [06](06-prizes.md) | Both award tables and the annual report section “More funds for players than ever before” | Individual receipts or other remuneration |

Some links need a reader's help. The 2017 host notice can also be reached by following the election date in World Rugby’s 2021 account. The FIFA annual report loads progressively. Scroll to the named heading. The [ballot data](data/ballot.csv) and [prize schedule](data/schedule.csv) allow a local replay without loading the websites.

## Local checks

From the root of the repository run the following offline checks.

~~~sh
python3 -BI centre/evidence.py
python3 -BI centre/verify.py
~~~

The first script rebuilds both output tables and figures in memory and compares each with the saved bytes. For the vote table, F means France, S means South Africa and I means Ireland. Each column such as `I_to_F` gives the first choice and the final choice. A switch means a move directly from one surviving finalist to the other. The squad file records whole US dollars, exact fractions and separate rounded percentages.

The [verification script](verify.py) compares the vote table with a second enumeration of 19 × 14 × 9 first-column combinations. It checks all 32 non-negative switch ceilings up to 31 and contrasts one switch with at most one. For football it compares seven rows against separately recorded amounts in thousands, checks the aggregate fund, and tests the share ordering for common squad sizes from one to 100. The algebra in the research note covers all positive common sizes.

The same script checks selected calculations from each fictional exercise, resolves local links, inventories external targets and compares the [print manifest](print.sha256) with the six case texts and the booklet. This does not repeat the live source audit or decide the merits of a proposed order.

## Print and revision

All 16 pages were rendered for review. The case prose was checked against the source files, including the separation of opening briefs from the changed facts and answers. All 16 bookmarks, 36 internal destinations and twelve distinct external targets were checked. A digest identifies a file version. It cannot establish the accuracy of its contents.

Where a later source changes, preserve the original date, identify the affected passage, and explain what the new evidence changes. Where a number changes, recompute the table and chart as well as the sentence that depends on it. A correction should tell the reader which decision, if any, would have been different.

The checks were conducted within the project. They are neither external academic review nor a trial of learner outcomes.
