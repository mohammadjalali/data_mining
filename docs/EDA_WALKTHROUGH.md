# EDA Walkthrough (Deliverable 1)

This doc is here so every single person on the team knows what's going on in the notebook, even the sections they didn't write. No jargon dump, just a plain explanation of what each part does and why it's there. Read this before the discussion session, seriously, because the instructors can ask anyone about any part.

The actual code lives in `notebooks/Group01_EDA_Code.ipynb`. This doc is the "what and why" that goes with it.

## Where we're at right now

The real dataset is in `data/acdc_members.csv` and the notebook runs top to bottom with real numbers. Sections 2 and 3 are done and evidence-backed. The rest still needs the group's own write-up prose swapped in against the real numbers, the decision log in section 3.7 needs to be reviewed and agreed, and the external data source for section 6 needs to be picked.

## Who owns what

- **Member A**: Sections 2 and 3, data loading and data quality
- **Member B**: Section 4, descriptive stats and charts
- **Member C**: Sections 5 and 6, feature engineering and the external data bonus
- **Everyone together**: Section 7, the synthesis at the end

Owning a section means you're the one who runs it, checks the output makes sense, writes up the findings, and can explain it cold if someone asks. It doesn't mean the other two ignore it. Everyone should skim the whole notebook before submission.

## Section by section

### 1. Business Understanding
Just framing. We're saying up front what ACDC actually wants (better marketing and retention through knowing their members) and which angles we're slicing the data from: value (who's worth the most), behavior (how people actually use the space), and a third angle we'll pick once we see what the data looks like.

### 2. Data Loading & Overview (Member A)
This is the "look before you leap" step. Load the file, check how many rows and columns we've got, what types everything is, what percentage of each column is missing, and whether there are duplicate members. This catches dumb problems early, like if member_id isn't actually unique, we need to know that before we build anything on top of it.

### 3. Data Quality Issues (Member A)
Same data, but now we're hunting for stuff that looks wrong rather than just missing, and for every problem we show how we found it. The section follows one story:

1. **Scan** every column with simple mechanical rules (wrong type, placeholder-like values such as 999 or -1, colliding spellings, very long tails, missing data). Each flag tells us where to look, so nothing depends on someone happening to notice it.
2. **Standardise** what is only formatting (duplicates, spellings, dates, text numbers). Each fix starts from a flag, shows the evidence, applies the fix, and checks that nothing was lost.
3. **List what is still wrong** as yes/no checks on every member, ranked in one chart by how many members each issue touches.
4. **Prove** the main issues: do the time columns agree with each other, are values impossible, can broken values be recovered from other columns, is the missing data random.
5. **Raw vs standardised** shows what the formatting fixes changed.
6. **Decision log** says, for each issue, why it matters for clustering, what we do, and why. A strange value is not automatically wrong (a repeated member ID could be a real second record, a swipe after the end date could be a returning member), so the evidence has to back each decision.

### 4. Descriptive Stats & Visualizations (Member B)
This is the bulk of the "get to know the data" work. We go group by group (demographics, plan and tier, engagement, add-ons, financial) and look at distributions and counts. For each group, the goal is to end with a one liner like "this looks useful for splitting customers into groups" or "this one's pretty flat across everyone, probably not a big differentiator." That judgment call is exactly what the instructors want to see, not just a wall of charts.

### 5. Feature Engineering (Member C)
This is where we build new columns out of the raw data because the raw columns alone won't tell the full story. A few examples:

- **Utilization ratio**: are people actually using what they're paying for, or just paying and not showing up
- **Tenure**: how long someone's been a member, a proxy for loyalty
- **Add-on breadth**: how many extra services someone uses, a sign of how "embedded" they are
- **Value per visit**: normalizes revenue by how often they actually come in
- **RFM score**: a classic recency, frequency, monetary blend, common in customer segmentation for a reason

Each one needs a clear reason attached to it in the notebook comments, since "we made a feature" isn't enough, we need to say why it should help split customers into meaningful groups.

### 6. Bonus: External Data Integration (Member C)
This is the optional bonus piece. We're grabbing one outside data source (an industry benchmark or country level stat) and using it to put our own numbers in context. Like, "our members average X visits a week, and industry benchmarks say Y." Keep it small and focused, this is a nice-to-have addition, not a second project.

### 7. Synthesis (everyone)
Once the real numbers are in, we come back together and answer four questions as a group:

1. What surprised us most, and what might that mean for clusters
2. What data problems are the riskiest for clustering, and how we're fixing them
3. What patterns point to natural groupings, and what we think those groups will look like
4. How would we explain this to someone at ACDC who isn't technical

These four answers basically become the slides. Write them like you're actually talking to someone, not like a report.

## What's left before we can call Phase 1 done

- [x] Get the real dataset and drop it into a `data/` folder, update `DATA_PATH` in the notebook
- [x] Run sections 2 and 3 for real (sections 4 and 5 run, but still need their write-ups)
- [ ] Review and agree the decision log in section 3.7, then fill in the writeups in sections 4, 5, and 7 with what we actually see
- [ ] Pick the external data source for section 6 and add it in
- [ ] Turn section 7's answers into the actual slide deck (3 to 5 content slides)
- [ ] Everyone reads the whole notebook, not just their own section, before the discussion
