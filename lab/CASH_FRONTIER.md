# When does the last venue fall off the list?

An extra bill arrives at 09.10. The treasurer thinks the board can still refer the arena option for consultation. The player representative wants to know exactly when that answer changes. Before using the tool, write down two neighbouring amounts that you think would lead to different decisions.

## Work through the hearing

Use Python 3.8 or later from the `lab` directory. These commands read the [six fictional records](fixtures/), work offline and leave the records untouched.

```sh
python3 -B cash_frontier.py --extra 100
python3 -B cash_frontier.py --extra 101
python3 -B cash_frontier.py --extra -100
```

The input changes **only** general commitments. A positive whole number adds a bill. A negative number models the release of an existing commitment. A release beyond what is committed is rejected. A successful result permits referral to the director. It never authorises a booking. Exit codes 0, 1 and 2 mean a referral is available, none is available, or the comparison could not be made.

For a second round, copy the fixtures, record a genuinely changed assumption and pass `--fixtures path/to/copy`. Rebuild the model whenever a quotation, cleared funds, signature, rule or travel scenario changes. Do not treat the restricted grant or an expected payment as cleared general funds.

<details>
<summary>Open the worked result after recording your decision</summary>

The [treasury figures](fixtures/cash.csv) F01 and F02 leave £4,400 before the [protected reserve](fixtures/policy.csv) P01. Deduct £500 to obtain £3,900. For [venue B](fixtures/plans.csv), Q02 and [offer O04](fixtures/offers.csv) put the delayed-transport cost at £3,800. The [signatures](fixtures/signoffs.csv) G04, G05 and G06 cover B in this packet.

| Change in general commitments | Spendable funds | Referral and reason |
| --- | ---: | --- |
| £100 released | £4,000 | B retains £200 above the reserve in the dearer scenario. |
| No change | £3,900 | B retains £100. |
| £100 added | £3,800 | B just meets the reserve. |
| £101 added | £3,799 | Escalate. The cheapest otherwise eligible option is £1 short. |

A misses the delayed journey requirements by one hour and four accessible places. G08 withholds technical sign-off for C. Even an unlimited increase in cash would leave both constraints in force. Ask the player representative to distinguish the evidence of seat capacity from evidence of a workable itinerary. Record the objection, who can resolve it and what must be confirmed before the duty director acts.

</details>

## Interpreting an unfamiliar packet

The field `maximum_extra_commitment_by_plan` gives each otherwise qualifying plan's inclusive cash ceiling with its decisive offer and signature references. A negative ceiling indicates the amount that would have to be released. For example, a ceiling of −£40 requires a release of at least £40. If the required release exceeds all existing commitments, the offer is unreachable by this change alone. Plans excluded for another reason appear separately, with references to the gates or scenario shortfalls.

The first further increase is measured **from the amount tested**. It is zero if cash already rules out every otherwise qualifying plan. It is null if every plan fails at least one non-financial test. A tie retains every cheapest admissible plan for the director. Travel burdens and individual consent still require human assessment.

## Why the shortcut works

For each plan that passes the non-financial conditions, subtract its most expensive quoted scenario from opening spendable funds. This difference is the ceiling. At an extra commitment of *d*, every ceiling at least *d* qualifies. The greatest ceiling belongs to the cheapest worst-case plan or plans. They remain on the list until all options fail. Sorting once allows each further count to use a binary search. The full [reconciliation](reference_agent.py) remains the source for the board brief.

Run `python3 -B -m unittest discover -v` and `python3 -B benchmark_frontier.py` to repeat the checks. The benchmark rotates the methods over five rounds and includes model preparation. It compares counts and tied shortlists. Repeated full reconciliation does additional drafting work. The stricter performance comparison is a cached linear scan of the same ceilings.

On 2 January 2027, one local Python 3.12.16 run gave these median elapsed times. Inputs and outputs were held in memory.

| Packet and number of changes | Full reconciliation | Cached scan | Indexed count |
| --- | ---: | ---: | ---: |
| Three plans, one change | 0.213 ms | 0.103 ms | 0.109 ms |
| Three plans, 10,001 changes | 1,155.836 ms | 4.432 ms | 3.235 ms |
| 1,000 synthetic bids, 10,001 changes | Seven spot checks only | 574.865 ms | 59.087 ms |

All checked results agreed. The larger exercise clones B's conditions and varies only the base fee. It checks every answer against independently calculated thresholds as well as the seven full reconciliations. The scan was slightly quicker for the single question. The indexed approach was about 9.7 times as fast as the scan on the largest synthetic batch. These timings concern this calculation on one machine. They establish neither faster board decisions nor better outcomes for athletes.

[Return to the exercise](README.md) · [Read the instructor notes](FACILITATOR.md)
