# Next Steps

Rolling status note. `PLAN.md` has the full checklist and detail for everything; this file just says
where we are right now and what to do next. Update this file as work progresses; put actual detail in
`PLAN.md` next to the relevant checkbox, not here.

## Current status

Deliverable 1 (target 4 Nov 2026) is unblocked and in progress. See `PLAN.md` Phase 1's status note for
the full detail on what's cleaned and what's still open. Short version: the notebook runs top-to-bottom
with no errors, data quality fixes for 7 issues are in place, and a draft (not final) synthesis exists
in §7. A first-pass LaTeX skeleton for Deliverable 2's report exists in `report/` (see `PLAN.md` §2.5)
even though clustering work hasn't started.

## Immediate next actions

1. Decide how to handle the detected-but-unfixed impossible values (`PLAN.md` §1.2 note): negative
   visits/renewals/lifetime_value, backwards membership dates, out-of-range ages, actual > entitled
   visits.
2. Rewrite the §7 synthesis draft in the group's own words (`PLAN.md` §1.5) and fill in the real
   write-up prose for sections 1.1-1.4 (owners per the notebook's ownership map).
3. Pick the external data source for the Bonus (`PLAN.md` §1.4).
4. Turn synthesis into `Group01_EDA_Slides.pdf` (`PLAN.md` §1.6).
5. Re-run the notebook fresh right before submission (`PLAN.md`'s ongoing checklist).
