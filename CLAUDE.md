# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

This repository currently contains only `guide.md`, the assignment specification for a coworking-membership
customer-segmentation project (ACDC dataset). There is no code, notebook, dataset, or build tooling here yet —
those will be added as the group works through the deliverables. There are no build/lint/test commands to run
until that code exists.

## What this project is

Consulting-style data mining project: segment Amazing Creative Desk Coworking (ACDC) members using
unsupervised learning, from multiple perspectives (value-based, behavioral, others), following CRISP-DM.
Full requirements, grading, and dataset schema are in `guide.md` — read it before doing any work here.

## Deliverable structure (see guide.md for full detail)

- **Deliverable 1 — EDA**: `GroupXX_EDA_Code.ipynb` + `GroupXX_EDA_Slides.pdf` (max 5 content slides).
- **Deliverable 2 — Clustering**: `GroupXX_Clustering_Code.ipynb` + `GroupXX_Clustering_Report.pdf`
  (max 10 content pages, template-based). Must apply ≥2 clustering algorithms per perspective and merge
  perspectives into one final segmentation.
- **Deliverable 3 — Discussion**: in-person individual assessment, no artifact to produce.

File naming (`GroupXX_...`) must be followed exactly as specified.

## Hard constraints to respect when producing any deliverable content

- **AI usage must be disclosed.** Deliverable 2's report requires a mandatory "AI Usage Statement" annex
  naming which AI tools were used and how (ideation, code assistance, refining, proofreading) — or stating
  explicitly that none were used. This annex, plus a Contribution Statement and Responsibility Statement,
  do not count toward the page limit.
- **Student contribution must exceed AI contribution.** Do not just generate final insights, business
  interpretations, or strategic recommendations wholesale — those must be the group's own analysis. AI
  assistance should read as assistance (code scaffolding, drafting help, proofreading), not as the
  substance of the interpretive/strategic content.
- Notebooks must execute cleanly top-to-bottom in a fresh environment with all outputs visible.
- Report is a hard **10-page maximum** (content only, excluding annexes); slides are **3–5 content slides**
  (excluding cover).

## Dataset schema

See `guide.md` §8.2 ("Annex: Dataset Information") for the full member-level variable dictionary
(demographics, plan/tier, visit/usage metrics, add-on usage flags, `lifetime_value`, etc.) — needed for
feature engineering decisions in both deliverables.
