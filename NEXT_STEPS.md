# Next Steps

The dataset blocker is cleared. Real data is in at `data/acdc_members.csv`, and
`notebooks/Group01_EDA_Code.ipynb` runs top-to-bottom with no errors against it.

## What's done

- `data/acdc_members.csv`: the real ACDC export (15,465 members, 31 columns), matching `guide.md` §8.2's
  schema.
- `notebooks/Group01_EDA_Code.ipynb`: loads the real file, runs clean end-to-end, and its "Data Quality
  Issues" section (§3) now documents and fixes real problems found in the export:
  - `gender`, `country`, `plan_tier`: inconsistent casing/whitespace/abbreviations, normalized into
    `gender_clean`, `country_clean`, `plan_tier_clean`.
  - `membership_start`, `membership_end`, `last_badge_swipe`: mix ISO (`YYYY-MM-DD`) and `DD/MM/YYYY`
    formats — parsed with `format="mixed", dayfirst=True`.
  - `membership_end`: uses a `1970-01-01` sentinel for members who haven't ended (not a null) — flagged
    into an `is_active` column and converted to `NaT`.
  - `lifetime_value`: loaded as text because of comma thousands-separators and a trailing `€` on some
    rows — cleaned and cast to float.
  - 15 fully duplicate rows found (not yet deduplicated — worth a group decision on whether to drop them).
- `docs/EDA_WALKTHROUGH.md`: plain-English explanation of every section, for the whole team.
- File naming updated from the `GroupXX` placeholder to `Group01` throughout.

## What's left for Deliverable 1 (target 4 Nov 2026)

1. Decide as a group whether to drop the 15 fully-duplicate rows found in §3, and add that decision +
   one line of reasoning to the notebook.
2. Fill in the real write-up prose next to each owner's section (the notebook has actual numbers now,
   the markdown commentary still needs writing).
3. Pick the external data source for the Bonus §6 (industry benchmark or country-level stats) and add
   the comparison.
4. Turn the §7 synthesis answers into `Group01_EDA_Slides.pdf` (3–5 content slides, insights-first).
5. Re-run the notebook fresh top-to-bottom right before submission to confirm it still executes cleanly.
