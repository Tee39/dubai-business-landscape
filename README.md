# Dubai Business Landscape Analysis

## Business Question

What does Dubai's business landscape look like, and which sectors are growing fastest?

## Data Source

Real, public data from [Dubai Pulse](https://www.dubaipulse.gov.ae/) — Dubai's official open
data platform, published by the Department of Economic Development (DED):

- **License Master** — one row per business license (dates, status, category)
- **Business Activities** — the activity-code taxonomy (sector names, ISIC codes)
- **License Activities** — the link table connecting individual licenses to their business
  activities (a license can carry several activities over time)

937,752 licenses and 3.08M license↔activity records, spanning 1956–2025.

> **Note on sourcing:** `dubaipulse.gov.ae` blocks direct downloads from outside the UAE. The
> data here was retrieved from Internet Archive Wayback Machine snapshots of the same official
> CSV exports (dated April 2025), since the resources are otherwise identical, real DED data.
> The third file (`license_activities.csv`) also isn't part of the commonly-referenced two-file
> DED dataset — it was tracked down separately because License Master and Business Activities
> share no join key on their own.

## Key Finding

> **Dubai issued 262% more new business licenses in 2024 than in 2019** (147,082 vs. 40,673) —
> and **Real Estate, Renting & Business Services**, already the city's second-largest sector,
> grew even faster at **272%** over the same five-year window, outpacing the market's own rapid
> growth. The sharpest single-year jump (+69.3%) landed in 2021, coinciding with the UAE's shift
> to 100%-foreign-ownership rules and the run-up to Expo 2020 Dubai.

Supporting numbers:
- Overall active-license rate: 57.3% (537,742 of 937,752)
- Top sectors by licensed companies: Trading & Services (360,059), Real Estate/Renting/Business
  Services (324,533), Construction (107,349)
- Highest sector "survival" rates (active-license share): Health & Social Work (72.7%),
  Agriculture (72.2%); lowest: Manufacturing (55.4%), Trading & Services (56.4%)

## Process

1. **Cleaned & merged real government business license records** (`notebooks/01_cleaning_and_eda.ipynb`,
   Python/pandas) — parsed inconsistent date formats, handled duplicate/embedded-header rows,
   resolved the license↔activity relationship, and engineered `is_active`, `years_active`,
   `issue_year`/`month`/`quarter`, `activity_count`, and `primary_activity_category`.
2. **Modeled the data in SQLite** (`data/processed/dubai_business.db`) across four tables —
   `licenses`, `license_activities`, `activities`, and a denormalized `license_sector` table
   built for dashboard performance — and wrote analytical SQL with CTEs and window functions
   (`LAG`, `RANK`) in `sql/analysis_queries.sql`.
3. **Built an interactive Streamlit dashboard** (`dashboard/app.py`) for exploring trends, sector
   breakdowns, and the headline finding.

### Scope changes from the original plan

Real government data didn't match a couple of initial assumptions, so the plan was adapted:

- **No area/zone field exists** anywhere in the raw data, so "business density by area" isn't
  part of this analysis.
- **License Master has no company name or business-activity column** — those live in the
  separate `license_activities` link table (see above), which was added to the pipeline.
- A license can carry **multiple business activities**, so "sector" is modeled as a
  license↔activity relationship (one-to-many), not a single column on the license.

## Dashboard

![Dashboard overview](dashboard/screenshot_overview.png)

Three sections:
- **Overview** — KPI cards (total/active licenses, sector count, latest full year's new licenses)
  and a yearly issuance trend line.
- **Sector Deep Dive** — top business sectors, filterable by license type and year range.
- **Key Insight** — the headline growth finding, with callout metrics and a 5-year sector growth
  chart.

Full page: `dashboard/screenshot_full.png`

### Run it

```powershell
.\venv\Scripts\Activate.ps1
streamlit run dashboard\app.py
```

Then open the URL Streamlit prints (defaults to `http://localhost:8501`).

## Tools

Python (pandas, numpy), SQL (SQLite, window functions/CTEs), Streamlit, matplotlib/seaborn,
Jupyter.

## How to Run

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Place the three raw CSVs in data/raw/:
#    license_master.csv, business_activities.csv, license_activities.csv

# 4. Run the cleaning/EDA notebook to build data/processed/
jupyter nbconvert --to notebook --execute --inplace notebooks/01_cleaning_and_eda.ipynb

# 5. (Optional) Explore the SQL analysis
#    sql/analysis_queries.sql — run against data/processed/dubai_business.db

# 6. Launch the dashboard
streamlit run dashboard/app.py
```

## Project Structure

```
dubai-business-landscape/
├── data/
│   ├── raw/                 (original CSVs — not committed, see note below)
│   └── processed/           (dubai_business_clean.csv, dubai_business.db)
├── notebooks/
│   └── 01_cleaning_and_eda.ipynb
├── sql/
│   └── analysis_queries.sql
├── dashboard/
│   └── app.py
├── README.md
└── requirements.txt
```

> `data/raw/*.csv` and `data/processed/*` are large (the raw files alone are ~650MB) and are
> excluded from version control — see `.gitignore`. Regenerate them via the steps above.
