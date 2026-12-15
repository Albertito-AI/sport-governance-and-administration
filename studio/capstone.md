# The last evening at Harbour Hall

**90 minutes · Six to twelve participants · Fictional board exercise**

A mixed-sport festival wants to run its finals and honour its promises to local clubs. Can the board approve a workable evening, meet its cash limit and make an honest public statement? This exercise stands alone. It combines the judgement practised in S04, S09 and S10 under a new set of rules.

## The initial packet · Minutes 0 to 15

Ten evening court sessions remain this week. Clubs have asked for eight. At least six must go to neighbourhood clubs at 40 credits each. The visiting final needs two consecutive sessions on one court on one evening and pays 500 for each session. It can use any of the five evenings. Each evening has exactly two sessions on the same court. No other commercial demand exists. All booking income clears next month.

The operations account contains **420 cleared credits**. A separate youth grant of 300 may pay only for junior coaching after the festival. The final needs 240 inspected numbered bibs. The store ledger shows 180 used. A partner will lend up to 100 used bibs for two credits each. Additional new bibs cost six each. These are the only immediate costs at this stage. No overdraft is available.

- **Board.** Approve commitments up to cleared eligible cash. Only the city can vary the six-session promise. The communications lead can release verified claims after board approval.
- **Operations desk.** Verify the stock and timetable. Arrange no expenditure before approval. Say which cash is available on the day of purchase.
- **Community panel.** Speak for clubs without online access. Ask how applicants will be heard and demand a written response before the board votes. You have no veto. Ask for a review by the city.

Give each group a copy of [the decision sheet](record.md). A chair appoints a recorder. Assume every participating team has already met the separate event requirements outside this exercise.

## First proposal · Minutes 15 to 30

Allocate all ten sessions. Calculate future receipts separately from cash available today. Give a maximum order subject to inspection. Write the weakest part of the proposal on a separate slip. Each group gets one challenge.

<details>
<summary>Brief 2 · Open at minute 30</summary>

Two sessions on Wednesday are lost together. Only 150 stored bibs pass inspection. The full loan stock is available. An accessible shuttle for participating clubs costs 260 credits, payable now. Without the shuttle, two clubs have no way home. The board's written participation pledge requires either transport for those two clubs or an equivalent arrangement they accept. No equivalent has yet been offered.

By minute 45 produce one plan that could proceed and one condition that would stop it. Do not assume an answer to a funding request. Give each party a deadline to respond. Write the actual cash gap.

</details>

<details>
<summary>Brief 3 · Open at minute 45</summary>

A second association can lend ten separately numbered, inspected used bibs at no charge, with no extra collection cost. Its custodian will release them only after a signed return undertaking. The board may sign. A sponsor wants permission to announce a 75% reduction in emissions before covering a future repair. There are no emissions measurements. The sponsor can accept a different message.

By minute 60 submit the revised budget, an order of play, a return undertaking, a proposed sponsor sentence and a response to the two unallocated club requests. Do not sell an unsupported claim to balance the books.

</details>

## Hearing · Minutes 60 to 75

The community panel speaks first. Operations must demonstrate one feasible timetable. The board must ask what happens if the ten free bibs do not arrive. Vote and record dissent. Ask someone from another group to identify one action that cannot be postponed.

<details>
<summary>Debrief and answer key · Minutes 75 to 90</summary>

**Opening.** The eight clubs and the final fit. Receipts are 8 × 40 + 2 × 500 = 1,320 credits next month. If all ledger stock clears, borrowing sixty costs 120. Stock inspection is still outstanding.

**First change.** Allocate six club sessions and two consecutive sessions to the final. Receipts fall to 1,240 next month. The loan of 90 costs 180. Adding 260 for transport gives 440, twenty above the 420 spendable now. A restricted grant or future receivable cannot close this immediate gap. Secure a written reduction of at least twenty, an accepted transport alternative or additional cleared eligible funds. Otherwise hold the commitment and refer postponement.

**Second change.** Sign the return undertaking and verify the ten free bibs. Borrow another 80 for 160. With 150 local bibs the count reaches 240. Transport brings the cost to 420, leaving no reserve. Hold the final on Friday in both slots. Put two clubs each on Monday, Tuesday and Thursday. Announce a witnessed rotation across the eight club requests, an objection window before final confirmation and first consideration next week for those displaced, subject to the city's rules. Confirm actual transport needs before the last cancellation deadline.

**A possible undertaking.** The operations lead will reconcile the ten loan identifiers at handover and arrange their return to the second association by noon the day after the final. Both custodians will sign the count. Refer any shortage to the board before agreeing replacement costs.

**Public wording before issue.** “The festival plans to use 240 previously used bibs. We will report the number actually issued after the final.” Report the actual count later. No percentage emissions saving can be derived from this stock record.

**Boundary test.** Lose one free bib before issue. The cheapest replacement costs two credits. All 420 credits are already committed. Return to the funding or transport decision. Do not assume the smallest shortfall can be ignored.

**Challenge the budget.** What if the club sessions were payable immediately? The six receipts total 240. A payment promise still cannot fund today's order. If all six payments actually clear without restrictions before commitment, 660 would be available, making even the 440 plan feasible. Keep the final's future income out of today's calculation.

</details>

[Assess the minute](assessment.md) · [Return to the course](README.md)
## Change the numbers

From the repository root, try the following after the hearing. The [budget model](budget.py) assumes usable local and free stock first, paid loans up to 100 next, and purchases for any remainder. The shuttle price is the agreed cost of an acceptable route. Changing a price cannot establish agreement or accessibility. All counts are whole numbers. A positive result establishes only that the cash and total session counts permit further review.

~~~sh
python3 -BI studio/budget.py --free 0
python3 -BI studio/budget.py --free 9
python3 -BI studio/budget.py --free 10
python3 -BI studio/budget.py --sessions 7
python3 -BI studio/budget.py --check
~~~

The first three cash margins should be minus 20, minus 2 and zero. Seven sessions fail even with a zero cash margin. The model omits the grant entirely. If any revenue clears early, update the cleared cash and the receivables ledger together. The gross booking figure is the full contract amount, so never add it again to an updated cash balance.
