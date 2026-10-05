# Team guide: read the notebook and prepare for the discussion

*AI-assisted draft. Use it as a study plan, then check every claim against the notebook yourself. That is also good practice for the discussion.*

The EDA discussion is 10 to 15 minutes with the instructors. They ask about the analysis and the method, and every member can be asked about every section, not only their own (the notebook says so too). The later individual assessment (Deliverable 3) goes deeper, so the work you do now pays off twice.

What the instructors want to see (guide.md, 4.1 and 4.2): a systematic workflow, evidence for what you claim, and insights, not just descriptions. The best defence is always the same three steps: **say what you found, show where in the notebook you proved it, say why you chose that action and not another.**

## 1. The story in 60 seconds (everyone must be able to say this)

> ACDC has 15,450 members and 74% have already left. The raw file had real problems: 22.5% of members break at least one rule, from a placeholder end date to impossible values. We found each problem with a column scan, proved it with a check or chart, and either repaired it, set it to missing, or kept and flagged it, with a written reason for each. After that, three things stand out. Plan tier explains how much a member is worth, but not how they behave. A group of premium members still pay but almost never come, which is the main retention risk. And value and behaviour are almost independent, so we will cluster from several perspectives in Deliverable 2. A quick preview suggests about five groups.

## 2. How to read the notebook (about 90 minutes the first time)

Read in this order, and in each section read **the markdown first, then the output, then the code**. Do not start with the code.

| Step | Section | Time | What to get out of it |
|---|---|---|---|
| 1 | 1 Business understanding | 5 min | Why ACDC cares, and what decisions the segments should support |
| 2 | 2 Loading and overview | 5 min | Size, types, what is missing at first sight |
| 3 | 3.1 and 3.2 | 20 min | How the column scan works, and what standardising fixed. This is the part where you will be asked "how did you find that?" |
| 4 | 3.3 to 3.5 | 20 min | The register of issues (the big bar chart) and the evidence cells behind the biggest ones |
| 5 | 3.7 and 3.8 | 15 min | The decision log. Read every row. This is your main defence document |
| 6 | 4 | 10 min | Only the **Takeaway** boxes, then look at the charts |
| 7 | 5 | 10 min | Why each engineered feature exists (table in 5.1) |
| 8 | 6 and 8 | 5 min | The two bonuses: what they add, in one sentence each |
| 9 | 7 | 10 min | The synthesis. The four questions from the guide are answered here |

**How a typical evidence cell is built.** It starts with a comment that is the question ("does `days_since_last_visit` agree with the dates?"), then runs a check, then prints a number or draws a chart. If you can say the question and the number for a cell, you understand it.

**Run it yourself once.** From the project folder: `uv sync`, then `uv run jupyter lab`, open the notebook and use Run All. It takes a moment, and it is the best way to see that nothing is hidden. Teammates also run `python3 scripts/setup_git.py` once so git does not conflict on notebook outputs.

## 3. Numbers to know by heart

| Number | Meaning | Where |
|---|---|---|
| 15,450 | members after dropping 15 repeated rows | 3.2 |
| 74% | members who already ended (87% hot desk, 43% dedicated desk) | 4.2, 7 |
| 3,478 (22.5%) | members breaking at least one rule | 3.3 |
| 3,954 | members with end date 1970-01-01 (a placeholder for "no end date") | 3.4 |
| 1,298 | members with `days_since_last_visit` = 999 | 3.4 |
| 1,742 (11.3%) | lifetime value exactly 0, treated as missing | 3.5 |
| 597 | members starting on 2021-01-01, tenure cut off, kept and flagged | 3.4 |
| 1,374 of 2,134 | active premium members using less than a fifth of their plan | 7 |
| 0.93 and 0.10 | rank correlation of lifetime value with tenure and with utilization | 5.3 |
| 40% | share of the spread in value explained by plan tier | 5.3 |
| 67% | share of lifetime value held by the top 10% of members | 4.5 |
| 0.32 to 0.35 | preview silhouette, flat from 3 to 7 groups; we expect 4 to 6, working hypothesis 5 | 7 |
| 2.3 to 4.2 times | how much more often independents usually work from home (Eurostat) | 6 |

## 4. Decisions you must be able to defend

For each one, practise the three parts: the evidence, the reason, the alternative. The full text is in the decision log (3.7).

| Decision | Evidence | Reason in one line | What would have changed our mind |
|---|---|---|---|
| Drop 15 repeated `member_id` rows | Identical in every column, all in the last 15 rows | Export artifact, so counting them twice would bias every cluster | Different values would suggest a renewal or re-join, so we would keep them |
| Replace 1970-01-01 by an `is_active` flag | Those members swiped a median of 19 days before the extract, ended members 351 | The date is a placeholder for "no end date", not a real date | If the date were spread across years, it would be real |
| Treat 999 as missing, recompute recency | 97.6% have a normal visit history | 999 is not "never visited" | If they had no visits at all, 999 would be a meaningful value |
| Lifetime value 0 set to missing | Same tenure, visits and renewals as paying members, and the smallest positive value is 12 | A member with months on a paid plan cannot have paid nothing | Complimentary memberships could exist, so we keep a flag and compare with and without |
| Keep the 82 negative lifetime values | Small amounts (median 704 against 1,668) | They are small and cannot be explained from the data (a refund or credit is possible but unconfirmed), so we keep them and use a signed log | If they were huge or random, we would drop them |
| Keep high lifetime values, use a log transform later | Top 10% hold 67% of value | They are the most valuable members, not errors | Only a data entry error (for example a value of 3 million on a hot desk) would justify removal |
| Keep and flag the 597 members who start on 2021-01-01 | 42 times an average day, looks like the start of the records | Tenure is a minimum, but the rest of their row is fine | If their other columns were wrong too, we would drop them |
| Set impossible values to missing, impute in Deliverable 2 | Range checks against the data dictionary | A guess now would hide the problem and the imputation belongs with the modelling steps | n/a |

## 5. Mock questions, by section

Practise answering out loud, with the notebook section in mind. Aim for 30 to 45 seconds each.

**Data quality**
- How did you find the spelling and casing problems? (Column scan, 3.1: the rules flag labels that differ only by case or spaces, and the chart shows the variants.)
- Why not just delete rows with problems? (22.5% of members, and many problems sit in a single column.)
- Why is a repeated `member_id` not always an error?
- Why did you not fill missing values straight away? (We separate cleaning from modelling: every fill is a modelling choice, so it comes with Deliverable 2 and a flag.)
- Is the 1970 date really a placeholder? What is your evidence?

**Descriptive analysis and features**
- Why use the median and not the mean for lifetime value? (Very skewed: median 1,639 against mean 7,279.)
- What is `utilization_ratio` and why is it useful? (Actual visits divided by entitled visits. It separates "paying and using" from "paying and absent" inside the same tier.)
- Why do you say age and gender are weak for segmentation? (3.5 and 5.3: they explain almost none of the spread in value or usage.)
- What does the rank correlation of 0.93 between value and tenure tell you? (They move together, so a value view is mostly a tenure and tier view.)

**Insights and next steps**
- What is the most surprising finding? (Paying but absent premium members.) What are its limits? (We assume they pay because the membership has not ended, and there is no payment history.)
- Why five groups? (Preview only. Silhouette is flat from 3 to 7, seven makes a group of 79, so 4 to 6 with 5 as hypothesis.)
- How will you handle the 74% who already left? (Treat lifecycle as its own perspective and check clusters separately for active members.)
- What would you do differently with more data? (Visit by visit history, payment history.)

**Bonuses**
- What does the Eurostat data add? (Outside support: independents are 2.3 to 4.2 times more likely to usually work from home, which fits a base of 72% individual accounts. It supports the picture, it is not proof for our members.)
- What can the dashboard do that the notebook cannot? (Lets a non-technical person filter and drill down.)

## 6. Words you may be asked to explain

- **Placeholder / sentinel:** a fake value standing for "unknown" (1970-01-01, 999, -1).
- **Censored:** cut off by the start of the records, so the true value is larger (tenure of the 597).
- **IQR rule:** flags values far outside the middle half of the data. It flags, it does not prove an error.
- **Rank correlation:** how well two variables move together in order, robust to skew.
- **Eta squared (rank based):** the share of the spread in a number explained by a category. 0 is nothing, 1 is everything.
- **Signed log:** a log transform that also works for negative values.
- **k-means and silhouette:** k-means makes k groups around centres; silhouette scores how well separated the groups are (1 is best, 0 is overlapping).
- **CRISP-DM:** the project cycle (business understanding, data understanding, data preparation, modelling, evaluation, deployment). This deliverable covers the first two and starts the third.

## 7. A simple preparation plan for the team

1. **Day 1, alone:** read the notebook as in section 2 and write down 5 questions you could not answer.
2. **Day 2, together (1 hour):** each person explains one section to the others without looking at the screen. Then swap sections. Whoever does not own a section explains it too.
3. **Day 3, mock defence (30 minutes):** one person plays the instructor and asks questions from section 5 plus their own. Time the answers.
4. **Last day:** run the notebook from scratch (`uv run python scripts/make_submission.py d1 --execute`), read the slides with the speaker notes (`slides/SPEAKER_NOTES.md`), and agree who answers what.

## 8. Do and do not in the discussion

- **Do** point to the evidence ("in 3.4 we checked this by...") instead of arguing from memory.
- **Do** say "we assumed" when something is an assumption (for example that paying-but-absent members still pay). Instructors reward honest limits.
- **Do** be open about AI help. The guide requires the AI Usage Statement, and you should be able to explain every line you present. If you cannot explain a cell, read it again before the session.
- **Do not** claim results the notebook does not show (for example "we proved five clusters"; we only previewed them).
- **Do not** blame the data when a decision was ours. Say what we did and why.
- **If you do not know:** say what you would check and where in the notebook you would look.

## 9. Self-check before the session

- [ ] I can tell the 60 second story without notes.
- [ ] I can open any section and say its question and its main number.
- [ ] I can defend each row of the table in section 4, including the alternative.
- [ ] I ran the notebook myself and it finished without errors.
- [ ] I know which parts are bonus work and what they add.
- [ ] I know what we will do in Deliverable 2 and why.
