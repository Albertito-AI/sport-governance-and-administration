# What can a total settle?

**Two reproducible studies in international sports governance**  
Albert Tan Sin Hon · Programme director · 15 December 2026 · Working research note

A host gains six votes. A champion earns the highest scheduled award. In each case, a plausible second sentence changes the question. Who supplied the six votes? Whose players had the largest share? The first question admits several answers even with flawless arithmetic. The second has a definite answer once we agree what belongs in the denominator.

The examples are purposive. They illustrate two kinds of inference available to an administrator reading public records. They cannot establish how often either mistake occurs. The studies apply established methods. No priority claim is made for the mathematics.

## 1. How much of an alliance can we recover from a ballot?

### Record and assumptions

[World Rugby’s announcement of 15 November 2017](https://www.rugbyworldcup.com/news/294487/world-rugby-awards-rwc-2023-to-france), opening two paragraphs after the date, and its [host account of 17 February 2021](https://www.world.rugby/news/617527/host-selection), first paragraph, agree on both rounds for the 2023 tournament. The second links to the first. Two texts from one body do not give us a second set of ballots.

| Bid | First round | Final round |
|---|---:|---:|
| France | 18 | 24 |
| South Africa | 13 | 15 |
| Ireland | 8 | Out |
| Total votes | 39 | 39 |

The [input](data/ballot.csv) records zero for the eliminated bid in the final as a structural zero. Assume 39 continuing voting units, each with one choice per round. Treat units as separately movable integers. The equal totals alone do not establish identical participation. Delegations might control several votes and rules might constrain them to move together. We make no inference about individual delegates.

### Identification

This is an application of the method of bounds, discussed by Alexander A. Schuessler in [“Ecological inference”](https://pmc.ncbi.nlm.nih.gov/articles/PMC33746/), *Proceedings of the National Academy of Sciences* 96 (1999), 10578–10581, in the discussion of minimum and maximum possible cell counts. The question concerns a cell in a table whose row and column totals are known. No assumption about voting probabilities is needed.

Let $i$ count votes going from Ireland to France, $x$ votes going from South Africa to France, and $y$ votes going from France to South Africa. France gains six, so

$$
i+x-y=6.
$$

For any $i$ from 0 through 8, choose $x$ from $\max(0,6-i)$ through 13 inclusive. The equation fixes $y=x+i-6$. This value never exceeds 15 and so fits within the original 18 French votes. Every remaining cell follows by subtraction. We have counted each possible table exactly once. The number is

$$
\sum_{i=0}^{8}\left(14-\max(0,6-i)\right)=105.
$$

Two reconstructions show why both endpoints matter.

| Original bid | To France in A | To South Africa in A | To France in B | To South Africa in B |
|---|---:|---:|---:|---:|
| France | 18 | 0 | 16 | 2 |
| South Africa | 6 | 7 | 0 | 13 |
| Ireland | 0 | 8 | 8 | 0 |
| Final | 24 | 15 | 24 | 15 |

In A no vote for Ireland moves to France. In B every one does. Each table describes aggregate flows. It may stand for many arrangements of named voters. Giving each of the 105 tables equal weight would introduce an unsupported probability model.

### Which extra fact would help?

Suppose a hypothetical audit bounds the number of switches between the two finalists by $c$. Then $x+y\le c$. For any fixed $i$, the smallest possible $x+y$ is $|6-i|$, attained by switching in only one direction or making no switch. Hence every integer in the interval below is feasible, and no other integer is.

$$
\max(0,6-c)\le i\le\min(8,6+c).
$$

![A cap of zero forces six votes. One allows five to seven. A cap of six admits zero to eight.](data/transfers.svg)

For $c=0,1,2,3,4,5,6$ the counts of compatible tables are respectively 1, 3, 6, 9, 13, 17 and 22. The cap of six leaves **all nine possible values** of the quantity we asked about, even though it rules out 83 tables. An audit can eliminate most reconstructions and leave the answer just as uncertain. No such audit is attributed to World Rugby.

**Challenge.** If exactly one vote switched between finalists, can six votes have gone from Ireland to France? No. Either $x=1$ or $y=1$, with the other zero. The only possible counts are five and seven. A range with its middle filled in would mislead. That is why the program treats a ceiling and an exact count differently in its tests.

[All 105 tables](data/transfers.csv) · [Teaching file and counterexample](02-federation.md)

## 2. When did the largest award mean a smaller share?

### Record and assumptions

[FIFA’s announcement on 8 June 2023](https://inside.fifa.com/tournaments/womens/womensworldcup/australia-new-zealand2023/media-releases/new-payment-model-guarantees-support-for-every-fifa-womens-world-cup-2023-tm) supplies separate association and player schedules for the 2023 Women’s World Cup. The [squad announcement of 11 July](https://vod.fifa.com/tournaments/womens/womensworldcup/australia-new-zealand2023/news/fifa-womens-world-cup-2023-tm-squad-lists-officially-confirmed) confirms 32 squads of 23. For a check on scale, see the [2023 annual report](https://inside.fifa.com/official-documents/annual-report/2023/competitions/fifa-womens-world-cup-australia-and-new-zealand-2023/marketing-commercial-broadcast-communications), under “More funds for players than ever before”. That section may load after scrolling. It separates a US$110 million performance fund from preparatory support and the club programme.

The [input schedule](data/schedule.csv) uses US dollars. We treat each amount as payable at the final position reached, once. Sixteen sides finish in the groups, eight in the round of 16, four in the quarter-finals and one in each of the remaining four positions. The counts are derived from the bracket. A team finishing third is counted only in third place.

### Method and result

For one side let $A$ be the association allocation and $p$ the per-player amount. Define the squad share as $23p/(A+23p)$. All rankings use exact fractions. Only the display rounds percentages.

| Finish | Teams | Per player | Per association | All 23 players on one side | Squad share |
|---|---:|---:|---:|---:|---:|
| Group stage | 16 | 30,000 | 1,560,000 | 690,000 | 30.67% |
| Round of 16 | 8 | 60,000 | 1,870,000 | 1,380,000 | 42.46% |
| Quarter-finals | 4 | 90,000 | 2,180,000 | 2,070,000 | 48.71% |
| Fourth | 1 | 165,000 | 2,455,000 | 3,795,000 | 60.72% |
| Third | 1 | 180,000 | 2,610,000 | 4,140,000 | **61.33%** |
| Runner-up | 1 | 195,000 | 3,015,000 | 4,485,000 | 59.80% |
| Champion | 1 | 270,000 | 4,290,000 | 6,210,000 | 59.14% |

![Scheduled dollars rise at each step. Squad share peaks in third place, then drops at second and first.](data/shares.svg)

The champion’s allocation per player exceeds the third-placed amount by US$90,000. The squad share falls by about 2.19 percentage points between those two positions. The association component increases by about 64.37% while the individual award increases by 50%.

Does the ranking depend on 23? For any common positive squad size $m$, comparing $mp/(A+mp)$ between two sides gives the same order as comparing $p/A$. Cross-multiplication cancels the common term and the positive factor $m$. This proves a limited robustness result. Different squad sizes across finishing positions could change the order. Other payments change the question.

Multiplying each row by the number of teams gives **US$61.01 million** for associations and **US$48.99 million** for players. Their sum reproduces the reported performance fund. The players’ aggregate share is 44.54%. This is a ratio of sums. An unweighted average of the seven percentages gives a group-stage exit and a championship the same influence despite different numbers of teams and different awards.

### What the calculation leaves open

The [players’ union survey of 29 November 2023](https://www.fifpro.org/en/articles/2023/11/four-key-learnings-from-fifpro-s-women-s-world-cup-player-survey), first finding, expressly excludes tournament performance prizes from its income comparison. Those observations cannot validate these individual payments. Nor does the reconciliation reveal the date, currency conversion, deductions or other arrangements under which any individual received money.

A useful follow-up would ask how many associations published a reconciled statement by a common date. Define the search period and languages in advance. Separate an inaccessible archive from an accessible report that lacks a reconciliation. Even a successful study of publication practices would still leave actual receipt as a separate question.

[Exact fractions and dollar totals](data/shares.csv) · [Teaching file and bargaining exercise](06-prizes.md)

## Reproduce or challenge

From the repository root run these commands with Python 3.10 or later. No third-party libraries or network access are needed.

~~~sh
python3 -BI centre/evidence.py
python3 -BI centre/evidence.py --cap 1
python3 -BI centre/evidence.py --cap 1 --ireland 4
python3 -BI centre/verify.py
~~~

The second command permits five, six or seven votes from Ireland to France. The third deliberately asks for an impossible four and returns zero compatible tables. The [calculation](evidence.py) compares both output tables and both plots against the committed copies. The [checks](verify.py) use an independent enumeration and compare the shares by exact arithmetic. An intentional change to the underlying design requires checking the inputs and prose before using `--write` to regenerate the four data products.

[Return to the centre](README.md) · [Design a replication](research.md)
