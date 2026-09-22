# EDA Walkthrough (Deliverable 1)

This doc is here so every single person on the team knows what's going on in the notebook, even the sections they didn't write. No jargon dump, just a plain explanation of what each part does and why it's there. Read this before the discussion session, seriously, because the instructors can ask anyone about any part.

The actual code lives in `notebooks/Group01_EDA_Code.ipynb`. This doc is the "what and why" that goes with it.

## Where we're at right now

We don't have the real ACDC dataset loaded yet. The notebook is fully built out and ready to go, it just needs the actual data file dropped in and the `DATA_PATH` variable pointed at it. Once that happens, everyone should re-run their section, look at the real numbers, and fill in the markdown writeups with what actually shows up (not the placeholder text).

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
Same data, but now we're hunting for stuff that looks wrong rather than just missing. Things like people whose actual visits are higher than what their plan entitles them to (probably a data entry issue, not a superhuman customer), negative numbers where they shouldn't exist, or ages that don't make sense. The point isn't just to list problems, it's to say how each one could mess up clustering later and what we're going to do about it (drop the row, fill in a reasonable value, or treat it as its own category).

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

- [ ] Get the real dataset and drop it into a `data/` folder, update `DATA_PATH` in the notebook
- [ ] Run every section for real, replace placeholder numbers with actual output
- [ ] Fill in the writeups in sections 3, 4, 5, and 7 with what we actually see
- [ ] Pick the external data source for section 6 and add it in
- [ ] Turn section 7's answers into the actual slide deck (3 to 5 content slides)
- [ ] Everyone reads the whole notebook, not just their own section, before the discussion
