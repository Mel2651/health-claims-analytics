import sqlite3
import random
from datetime import date, timedelta

#Seed initialization
random.seed(42)

#Init

age_groups= ["18-25", "26-35", "36-49", "50-64", "65+"]
plan_types = ["Basic","Standard","Premium"]
start_date = date(2019, 5, 12)
end_date = date(2026, 12, 31)            # fixed in the code, not date.today()
total_days = (end_date - start_date).days   # number of days between the two dates
 

#create and connect db
con = sqlite3.connect("health_claims.db")
cur = con.cursor()

#delete table 
cur.execute("DROP TABLE IF EXISTS claims")
cur.execute("DROP TABLE IF EXISTS members")

#Create db table
cur.execute("CREATE TABLE members(member_id INTEGER PRIMARY KEY, age_group TEXT, plan_type TEXT, signup_date DATE)")
cur.execute("CREATE TABLE claims(claim_id INTEGER PRIMARY KEY, member_id INTEGER, category TEXT, care_date DATE, reimbursement_date DATE, billed_amount REAL, reimbursed_amount REAL, FOREIGN KEY (member_id) REFERENCES members(member_id))")


#For

members= []

for i in range (200):
    days_after_start = random.randint(0, total_days)
    signup_date = start_date + timedelta(days=days_after_start)
    signup_date = signup_date.isoformat()

    age_group= random.choice(age_groups)

    plan_type = random.choice(plan_types)

    members.append((age_group, plan_type, signup_date))


cur.executemany ("INSERT INTO members(age_group, plan_type, signup_date) VALUES(?,?,?)",members) 
con.commit()

print(cur.execute("SELECT COUNT(*) FROM members").fetchone())
print(cur.execute("SELECT * FROM members LIMIT 5").fetchall())
print(cur.execute("SELECT plan_type, COUNT(*) FROM members GROUP BY plan_type").fetchall())
#close connection
con.close()