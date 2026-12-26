import sqlite3
import random
from datetime import date, timedelta

#create and connect db
con = sqlite3.connect("health_claims.db")
cur = con.cursor()

#Check if db already exist
cur.execute("DROP TABLE IF EXISTS claims")
cur.execute("DROP TABLE IF EXISTS members")

#Create db table
cur.execute("CREATE TABLE members(member_id INTEGER PRIMARY KEY, age_group TEXT, plan_type TEXT, signup_date DATE)")
cur.execute("CREATE TABLE claims(claim_id INTEGER PRIMARY KEY, member_id INTEGER, category TEXT, care_date DATE, reimbursement_date DATE, billed_amount REAL, reimbursed_amount REAL, FOREIGN KEY (member_id) REFERENCES members(member_id))")


cur.execute("PRAGMA table_info(members)")
print ("Members")
print ( cur.fetchall())
print( "Claims")
cur.execute("PRAGMA table_info(claims)")
print ( cur.fetchall())
print ("foreign key ")
cur.execute("PRAGMA foreign_key_list(claims)")
print ( cur.fetchall())
#close connection
con.close()