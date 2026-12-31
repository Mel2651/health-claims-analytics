# Health Claims Analytics
A small data pipeline: generate, clean, analyze and visualize synthetic health insurance claims.

## Context
This project builds a small data pipeline on synthetic health insurance claims. It generates the data, checks its quality, and uses SQL to answer business questions about costs and reimbursement delays. To make the data more realistic, 2% of the rows are intentionally dirty (negative amounts, typos, missing values), and the pipeline detects and rejects them.

The data is stored in SQLite, which needs no server and suits a single-user project. It contains two tables: `members` (200 members) and `claims` (1,500 claims with care dates in 2026).

**Tech stack:** Python (sqlite3, pandas, matplotlib), SQLite, SQL, Git.

## How to run

Requires Python 3. Clone the repository, then run these commands from the project root:

```bash
git clone https://github.com/Mel2651/health-claims-analytics.git
cd health-claims-analytics
pip install pandas matplotlib
python scripts/run_pipeline.py
```

The pipeline runs four steps:
1. `generate_data.py` creates the database with synthetic data;
2. `quality_checks.py` separates clean rows from rejected ones;
3. `run_queries.py` prints the SQL results;
4. `make_charts.py` saves three charts in `images/`.

The database `health_claims.db` is created automatically and is not stored in the repository.

## Data dictionary

**`members`**: one row per insured member (200 rows).

| Column | Type | Meaning |
|---|---|---|
| `member_id` | INTEGER | Unique member identifier (primary key) |
| `age_group` | TEXT | Age band of the member (18-25, 26-35, 36-49, 50-64 or 65+) |
| `plan_type` | TEXT | Contract level (Basic, Standard or Premium); an abstract label, coverage details are not modeled |
| `signup_date` | DATE | Date the member signed up (ISO format, YYYY-MM-DD) |

**`claims`**: one row per reimbursement claim (1,500 rows).

| Column | Type | Meaning |
|---|---|---|
| `claim_id` | INTEGER | Unique claim identifier (primary key) |
| `member_id` | INTEGER | Member who made the claim (foreign key to `members.member_id`) |
| `category` | TEXT | Type of care: GP, Dental, Optical, Physio or Pharmacy |
| `care_date` | DATE | Date of the care |
| `reimbursement_date` | DATE | Date the reimbursement was paid to the member |
| `billed_amount` | REAL | Amount billed by the provider, in euros |
| `reimbursed_amount` | REAL | Amount reimbursed to the member, in euros |

`claims_rejected` and `claims_clean` have the same columns as `claims`; `claims_rejected` adds a `reason` column.

## Data quality
About 2% of the rows (30 out of 1,500) contain deliberate errors, to simulate real-world data.

| Problem | Rows | Action |
|---|---|---|
| Negative billed amount | 5 | Rejected |
| Unusually high billed amount | 5 | Rejected |
| Missing reimbursed amount | 5 | Rejected |
| Reimbursed amount higher than billed | 10 | Rejected |
| Misspelled category | 5 | Rejected |
| Unusually long reimbursement delay | 5 | Rejected |

Some rows trigger two checks (the 5 negative billed amounts also count as reimbursed above billed), so the table adds up to 35 detections for 30 distinct rows.

`quality_checks.py` copies the problem rows into `claims_rejected` with a `reason` column, and the remaining 1,470 rows go into `claims_clean`. The raw `claims` table is never modified, and all analysis queries read from `claims_clean`.

## Key insights

**1. Optical is the most expensive category.**
Optical accounts for the largest reimbursed total (about €11,800), ahead of Dental (about €8,100) and Physio (about €7,900). A cost manager would start there to look for savings.

![Total reimbursed by category](images/cost_by_category.png)

**2. Physio reimbursements are the slowest.**
Physio takes 17.5 days on average, about 5.5 times longer than Pharmacy (3.1 days). This is the category to investigate to speed up payments.

![Average reimbursement delay by category](images/reimbursement_delay.png)

**3. Reimbursements grow over the year.**
Monthly payments rise from about €2,500-3,000 in the first half of 2026 to a peak of €4,425 in December. The last point (January 2027) is incomplete: it only contains late payments for December care.

![Monthly reimbursed amount](images/monthly_trend.png)

*All figures come from synthetic data and illustrate the analysis, not real-world results.*

## Next steps

On a real dataset, these errors would not be known in advance. With more time, I would:

- **Automate data profiling:** `profile_data.py` is run manually and the thresholds are hard-coded. I would run these checks inside the pipeline (for example with dbt tests or Great Expectations) and derive thresholds from the data distribution.
- **Add automated tests:** unit tests (for example with pytest) on the quality rules, to check that each type of dirty row is rejected and valid rows are kept, and data tests (dbt or Great Expectations) to check constraints such as unique keys and valid member references.
- **Orchestrate the pipeline** with Airflow, to schedule runs, retry failed steps and monitor them.
- **Use a data warehouse** such as Snowflake, to handle larger volumes.
- **Add dashboards** with Metabase, so non-technical users can explore the results without writing SQL.
- **Switch database:** SQLite fits this single-user project. With several users writing at once, or with real and sensitive data, I would move to PostgreSQL (concurrent writes, per-user access rights).

**Known limitations:**

- the data is synthetic, so the insights only illustrate the analysis;
- the chart queries are copied into `make_charts.py`; SQL views would keep a single source of truth;
- misspelled categories are rejected, but could be corrected with a mapping instead.