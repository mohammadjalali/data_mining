# Next Steps

Rolling status note. `PLAN.md` has the full checklist and detail for everything; this file just says
where we are right now and what to do next. Update this file as work progresses; put actual detail in
`PLAN.md` next to the relevant checkbox, not here.

## Current status

Deliverable 1 (target 4 Nov 2026) is unblocked and in progress. See `PLAN.md` Phase 1's status note for
the full detail on what's cleaned and what's still open. Short version: the notebook runs top-to-bottom
with no errors, the formatting problems are fixed, every data quality issue has its evidence in section 3, and a
decision log (3.7) holds the planned handling and the reason for each. Sections 1, 4-7 and the bonus exist as AI-assisted drafts that the group must rewrite. A first-pass LaTeX skeleton for Deliverable 2's report exists in `report/` (see `PLAN.md` §2.5)
even though clustering work hasn't started.

## Immediate next actions

1. Review the decision log (section 3.7) and the repairs applied in 3.8 of the notebook, and agree each decision.
2. Read sections 1, 4, 5, 6 and 7 (AI-assisted drafts written from the real numbers), rewrite them in the
   group's own words, and fill in the member names and student IDs in the notebook header.
3. Check the two bonuses: the external data (section 6, `data/external_eurostat_remote_work.csv`, with its credibility
   assessment) and the dashboard (section 8; `uv run streamlit run dashboard/app.py`). Decide whether to commit
   `data/acdc_members_analysis_ready.csv`, which the notebook regenerates.
4. Turn section 7 into `Group01_EDA_Slides.pdf` (`PLAN.md` §1.6, 3 to 5 content slides).
5. Re-run the notebook fresh right before submission (`uv sync`, then `uv run jupyter lab`) and rename nothing:
   the file is already `Group01_EDA_Code.ipynb`.
6. Remember to list the AI help in the AI Usage Statement (required for Deliverable 2, good practice for 1).
