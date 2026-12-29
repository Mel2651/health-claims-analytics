import sqlite3

#create and connect db
con = sqlite3.connect("health_claims.db")
cur = con.cursor()

# --- 1. Database overview ---

# List the tables and count them
print("TABLES IN DATABASE")
print(cur.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall())
print(cur.execute("SELECT COUNT(name) FROM sqlite_master WHERE type = 'table'").fetchone()[0])

# Number of rows per table
print("\nROWS PER TABLE")
for table in ["members", "claims"]:
    total = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table:<20} | {total}")

# Column names and types
for table in ["members", "claims"]:
    print(f"\n{table.upper()}\n")
    columns = cur.execute(f"PRAGMA table_info({table})").fetchall()
    print(f"{'column':<20} | {'type':<10}")
    print("-" * 33)
    for col in columns:
        print(f"{col[1]:<20} | {col[2]:<10}")


# --- 2. Column profiling ---

# Missing values: number of NULLs per column
print("\nMISSING DATA")
for table in ["members", "claims"]:
    print(f"\n{table}")
    columns = cur.execute(f"PRAGMA table_info({table})").fetchall()
    for col in columns:
        name = col[1]
        nb = cur.execute(f"SELECT COUNT(*) FROM {table} WHERE {name} IS NULL").fetchone()[0]
        print(f"{name:<20} | {nb}")

# Distinct values: compare with the total to spot IDs and categories
print("\nDISTINCT VALUES")
for table in ["members", "claims"]:
    total = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"\n{table} ({total} rows)")
    columns = cur.execute(f"PRAGMA table_info({table})").fetchall()
    for col in columns:
        name = col[1]
        nb = cur.execute(f"SELECT COUNT(DISTINCT {name}) FROM {table}").fetchone()[0]
        print(f"{name:<20} | {nb}")

# Columns grouped by meaning, as (table, column) pairs
dates = [("members", "signup_date"), ("claims", "care_date"), ("claims", "reimbursement_date")]
amounts = [("claims", "billed_amount"), ("claims", "reimbursed_amount")]
categories = [("members", "age_group"), ("members", "plan_type"), ("claims", "category")]

# Min / max: spot impossible or unusual values
print("\nMIN / MAX")
for table, name in dates + amounts:
    min_value, max_value = cur.execute(f"SELECT MIN({name}), MAX({name}) FROM {table}").fetchone()
    print(f"{name:<20} | {min_value} | {max_value}")

# Formats: count dates that are not written as YYYY-MM-DD
print("\nFORMATS (invalid dates)")
pattern = "[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]"
for table, name in dates:
    nb = cur.execute(f"SELECT COUNT(*) FROM {table} WHERE {name} NOT GLOB '{pattern}'").fetchone()[0]
    print(f"{name:<20} | {nb}")

# Distribution: number of rows per category
print("\nDISTRIBUTION")
for table, name in categories:
    print(f"\n{name}")
    rows = cur.execute(f"SELECT {name}, COUNT(*) FROM {table} GROUP BY {name} ORDER BY COUNT(*) DESC").fetchall()
    for value, nb in rows:
        print(f"{str(value):<20} | {nb}")


# --- 3. Consistency checks (between columns and tables) ---

checks = [
    # Missing values
    ("Missing reimbursed amount",
     "SELECT COUNT(*) FROM claims WHERE reimbursed_amount IS NULL"),

    # Categories outside the official list
    ("Invalid category",
     """SELECT COUNT(*) FROM claims
        WHERE category NOT IN ('Physio', 'Optical', 'Pharmacy','GP', 'Dental')"""),

    # Amount rules
    # Claims with billed_amount <= 0 are excluded here: they have their own check
    ("Reimbursed more than billed",
     """SELECT COUNT(*) FROM claims
        WHERE reimbursed_amount > billed_amount AND billed_amount > 0"""),
    ("Billed amount <= 0",
     "SELECT COUNT(*) FROM claims WHERE billed_amount <= 0"),
    # Normal billed amount is up to 220
    ("Billed amount > 220",
     "SELECT COUNT(*) FROM claims WHERE billed_amount > 220"),

    # Date rules
    ("Reimbursed before care",
     "SELECT COUNT(*) FROM claims WHERE reimbursement_date < care_date"),
    # Normal delay is up to 20 days
    ("Reimbursement delay > 20 days",
     """SELECT COUNT(*) FROM claims
        WHERE julianday(reimbursement_date) - julianday(care_date) > 20"""),
    ("Care before signup",
     """SELECT COUNT(*) FROM claims
        JOIN members ON claims.member_id = members.member_id
        WHERE claims.care_date < members.signup_date"""),

    # Duplicates
    ("Duplicate member_id",
     "SELECT COUNT(*) - COUNT(DISTINCT member_id) FROM members"),
    ("Duplicate claim_id",
     "SELECT COUNT(*) - COUNT(DISTINCT claim_id) FROM claims"),
    # Groups of claims sharing the same member, category, date and amount
    ("Identical claims",
     """SELECT COUNT(*) FROM (
            SELECT 1 FROM claims
            GROUP BY member_id, category, care_date, billed_amount
            HAVING COUNT(*) > 1)"""),

    # Foreign keys: claims whose member does not exist in members
    ("Orphan claims",
     """SELECT COUNT(*) FROM claims
        LEFT JOIN members ON claims.member_id = members.member_id
        WHERE members.member_id IS NULL"""),
]

# Each check counts the problematic rows: 0 means everything is fine
# print("\nCONSISTENCY CHECKS")
# for name, query in checks:
#     nb = cur.execute(query).fetchone()[0]
#     print(f"{name:<32} | {nb}")

#close connection
con.close()