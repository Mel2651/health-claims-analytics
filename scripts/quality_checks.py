import sqlite3

#create and connect db
con = sqlite3.connect("health_claims.db")
cur = con.cursor()

# clone claims to claims_rejected
#delete table 
cur.execute("DROP TABLE IF EXISTS claims_rejected ")
cur.execute("DROP TABLE IF EXISTS claims_clean ")
cur.execute("""
    CREATE TABLE claims_rejected AS
    SELECT *, 
        CASE
            WHEN reimbursed_amount IS NULL THEN 'Missing reimbursed amount'
            WHEN billed_amount <= 0 THEN 'Negative billed amount'
            WHEN billed_amount > 220 THEN 'Unusually high billed amounts'
            WHEN category NOT IN ('Physio', 'Optical', 'Pharmacy','GP', 'Dental') THEN 'Invalid category'
            WHEN reimbursed_amount > billed_amount THEN 'Reimbursed more than billed' 
            WHEN julianday(reimbursement_date) - julianday(care_date) > 20 THEN 'Reimbursement delay over 20 days'   
        END AS reason
    FROM claims
    WHERE reimbursed_amount IS NULL
    OR billed_amount <= 0
    OR billed_amount > 220
    OR category NOT IN ('Physio', 'Optical', 'Pharmacy','GP', 'Dental')
    OR reimbursed_amount > billed_amount
    OR julianday(reimbursement_date) - julianday(care_date) > 20
""")

cur.execute("""
    CREATE TABLE claims_clean AS
    SELECT * FROM claims WHERE claim_id
    NOT IN 
    (SELECT claim_id FROM claims_rejected)    
""")

con.commit()

# print(cur.execute("SELECT COUNT(*) FROM claims_rejected").fetchall())
# print(cur.execute("SELECT reason, COUNT(*) FROM claims_rejected GROUP BY reason").fetchall())
# print(cur.execute("SELECT COUNT(*) FROM claims_clean").fetchall())
print(cur.execute("SELECT COUNT(*) FROM claims_clean").fetchall())
print("rejected + clean:", cur.execute("""
    SELECT (SELECT COUNT(*) FROM claims_rejected)
         + (SELECT COUNT(*) FROM claims_clean)
""").fetchone()[0])
print("dirty rows in clean:", cur.execute("""
    SELECT COUNT(*) FROM claims_clean
    WHERE reimbursed_amount IS NULL
       OR billed_amount <= 0
       OR billed_amount > 220
       OR category NOT IN ('Physio', 'Optical', 'Pharmacy', 'GP', 'Dental')
       OR reimbursed_amount > billed_amount
       OR julianday(reimbursement_date) - julianday(care_date) > 20
""").fetchone()[0])



#close connection
con.close()