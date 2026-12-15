# Corrections to the teaching archive, version 1.0.0

Albert Tan Sin Hon · 15 December 2026 · [Zenodo deposit](https://doi.org/10.5281/zenodo.25232712)

Use this note alongside the original files. The [textbook](https://doi.org/10.5281/zenodo.24531222) has its own edition and citation.

## The Decision Room, S03, round 2B

**Page 8, the offline activity and the [club casebook](../studio/club.md#s03--who-worked-before-the-gates-opened).** Dropping the plate removes three afternoon steward shifts. The original answer overlooks a vacant scoring desk.

Without relief, the morning needs all twelve volunteers. The three trained scorers who helped on Friday then reach the two-shift limit. Nine volunteers remain eligible in the afternoon. Only one can score. Both desks must still be staffed.

**Corrected decision.** Ask the competition committee to drop the plate. If it agrees, the director can hire an afternoon scorer for 4,000 shillings. In the morning, two Friday helpers score. In the afternoon, the fourth trained volunteer and the paid scorer cover the desks. Seven other volunteers complete the afternoon team of nine. A second solution is to hire a morning steward and hold one Friday scorer back for the afternoon.

The [rota check](../studio/check.py) counts pairs of volunteer groups on duty, irrespective of desk assignments. It finds zero feasible rotas without relief, eight with one paid afternoon scorer and 24 with one paid morning steward. Run `python3 -BI studio/check.py` from the root of the corrected GitHub source.

## Event readiness, T08

The original workbook counted gate names and classifications separately. The two counts could balance when one gate lacked a classification and a blank row carried one. An incomplete checklist could then display “READY FOR PROMOTER”.

Use the [corrected workbook](../tools/T08_event_run_sheet_raci_and_readiness_gates.xlsx). It checks the classifications against the named rows. Check the original evidence and the identity and authority of each signatory as well. The promoter must still make the decision.

To reproduce the difference, take a copy of the archived T08. In Readiness clear E5, enter Y in E11 and mark F6 to F9 SIGNED. In the original, Release decision B10 shows “READY FOR PROMOTER”. With the same entries the correction returns “CHECK GATES”. The [16-case test](../scripts/check_t08.py) runs with Python 3.9 or later and LibreOffice Calc. The unmodified example remains on hold. These checks do not establish compatibility with every spreadsheet application.

## Running the session

The 25-minute plan allows five minutes **in total** for all three voices, from minute 3 to minute 8. Share the reading link so each participant can download a personal copy. Check the [rights notice](../RIGHTS.md) before distributing copies to a group. Statutory exceptions and third-party rights remain unaffected.

The six PDFs in the original deposit lack structural tags. Use the [case directory](../club/directory.md), [Markdown casebook](../studio/club.md) or [text decision sheet](../studio/record.md) for a reflowable reading route.
