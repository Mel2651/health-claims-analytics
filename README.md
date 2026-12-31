# Health Claims Analytics

## Context
This project builds a small data pipeline on synthetic health insurance claims. It generates the data, checks its quality, and uses SQL to answer business questions about costs and reimbursement delays. To make the data more realistic, 2% of the rows are intentionally dirty (negative amounts, typos, missing values), and the pipeline detects and rejects them.

The database contains two tables: `members` (200 members, signed up between May 2019 and December 2026) and `claims` (1,500 claims, with care dates in 2026).

**Tech stack:** Python, SQLite, SQL, Git.

### Design choices

- **SQLite** was chosen because I am the only one writing to the database, the data is synthetic, and the project runs without installing or configuring a server. With" several simultaneous writers, or real and sensitive data, I would switch to PostgreSQL, which handles concurrent writes and per-user access rights.
- **The database is rebuilt at each run**, which suits a test environment. In production, I would use migrations.
## How to run

## Data dictionary

## Data quality

## Key insights

## Next steps