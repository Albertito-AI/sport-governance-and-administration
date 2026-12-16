# Can a system be 97.5% accurate and still fail the trial?

[Academy](README.md) · [Decision record](record.md) · Seminar 06 · 45 minutes · Fictional exercise

## The problem

A volunteer brings an original certificate to the registration desk. The Meridian Games Federation’s new system has flagged her application for the advanced timekeepers’ course. A clerk tells her that a person will check it. She looks at the queue and asks whether that person will get to her before the list closes. At what point does a recommendation become a decision in practice?

## The file

A machine learning system reads course records and flags applicants who appear to lack the introductory qualification. This is the only eligibility condition. Everyone eligible has a place. Today’s predictions have been generated in advance. Applicants submit a portal form or a paper form scanned at the desk. Independent assessors checked every original in a completed trial. Their findings are the reference for this exercise.

| Route | Eligible applicants | Ineligible applicants | Eligible wrongly flagged | Ineligible wrongly cleared |
|---|---:|---:|---:|---:|
| Portal | 800 | 80 | 8 | 2 |
| Paper | 100 | 20 | 12 | 3 |

At 14.00 the training director must decide whether the system may set the order of review today. The federation requires at least 97% correct decisions overall in the trial. It also requires that on **each** route at most 3% of eligible applicants were wrongly flagged. Both tests must pass. A human registrar always decides eligibility from the original record. No applicant may lose a place because a review is unfinished.

If either test fails, staff must put the predictions aside and check every live application in receipt order. A separate clerk handles queries about the system. Review starts at 14.30. The initial list is due at 16.00. A separate appeals officer can correct decisions and restore places. Each applicant has 30 minutes from individual notice to challenge a decision at the desk or by telephone. Places remain reserved during review.

## Three voices

- **Supplier.** We can show which field the system read and the text it extracted. We have no evidence yet about why errors differ between routes.
- **Enquiries clerk.** The volunteer’s original shows a completion date. The output labels that field blank. I can inspect both without showing anyone else’s file.
- **Athletes’ council observer.** A candidate whose file is cleared in error may train without the prerequisite. How would that error reach an appeals officer?

## Before the change

Reconstruct the count of correct decisions and both wrongful flag rates. Write the director’s order. Then answer a different question. If one trial paper file is picked at random from those flagged, what is the chance that its owner was actually eligible? Explain why that answer differs from the rate in the federation’s rule.

<details>
<summary>Open at minute 18 · One registrar leaves</summary>

At 14.20 one registrar is called away. Today’s entire intake is 24 new files. Two registrars remain. Each takes exactly eight minutes per file, including notice. They can work simultaneously, each on one whole file at a time. No additional staff are available. Only the course chair may move the list deadline, by up to ten minutes on a request made before 14.30. The registrars can stay for that extension.

Find the smallest extension that lets the team finish. Draft a notice for the volunteer if the registrar confirms her qualification. Explain what happens if the chair declines the request.

</details>

<details>
<summary>Open at minute 32 · Reasons and challenge</summary>

**Trial decision.** There are 1,000 files. The two kinds of error are mutually exclusive. The system made 8 + 2 + 12 + 3 = 25 mistakes, so 975 decisions were correct. It passes the first test. Among those eligible, the system wrongly flagged 8 of 800 portal applicants, or 1%, and 12 of 100 paper applicants, or 12%. The second test fails. The director must order manual review in receipt order and withhold predictions from the decision makers.

**Whose risk?** Of 20 ineligible paper applicants, 17 were correctly flagged. Add the 12 eligible people flagged in error. Among these 29 flagged files, 12 belonged to eligible applicants, about 41.4%. The earlier 12% asks what happens to someone eligible. This calculation asks what a flag means. Neither fraction alone establishes the cause of the difference or predicts the next applicant’s result.

**Revised minute.** Each registrar can finish eleven files in 90 minutes. Two files remain. A balanced allocation takes twelve files each, or 96 minutes. Request a six-minute extension before 14.30. At 16.06 the last notice can issue, allowing a challenge until 16.36. If the chair declines, report the shortfall, reserve both outstanding places and refer completion arrangements to the chair. An incomplete list must be labelled provisional.

**Notice.** The registrar writes, “I verified the original certificate and confirmed your place. Ask the appeals officer at the desk or by telephone to correct any error within 30 minutes of this notice.” The enquiries clerk can separately explain that the system read the completion field as blank.

**Dissent.** Reviewing flags first could help the people waiting longest for clarification. That proposal would need authority to change today’s rule. Test it later against waiting times and errors in both queues. Include an independent check of clearances. The five wrongful clearances could go unchallenged by their beneficiaries.

**Transfer.** If nine of the twelve paper errors among eligible applicants were corrected with all else unchanged, would the trial pass? Yes. Paper reaches exactly 3%, portal stays at 1% and overall accuracy rises to 98.4%. A revised system would still need a fresh trial before relying on that expectation.

</details>

## Read against the file

The [OECD AI Principles](https://www.oecd.org/en/topics/sub-issues/ai-principles.html), under “Transparency and explainability”, connect information about an output with the ability to challenge it. What could this volunteer do with a confidence score alone?

Compare the [National Institute of Standards and Technology, Artificial Intelligence Risk Management Framework 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=35), table 3, MEASURE 2.11 and 3.3, printed pages 30–31. Pair the evaluation of bias with feedback from appeals. Which errors would a register of appeals miss? The percentages and deadlines here belong to the exercise.

[Return to the academy](README.md)
