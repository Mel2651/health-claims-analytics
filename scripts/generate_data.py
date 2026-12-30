import sqlite3
import random
from datetime import date, timedelta

#Seed initialization
random.seed(42)

#create and connect db
con = sqlite3.connect("health_claims.db")
cur = con.cursor()

#delete table 
cur.execute("DROP TABLE IF EXISTS claims")
cur.execute("DROP TABLE IF EXISTS members")

#Create db table
cur.execute("CREATE TABLE members(member_id INTEGER PRIMARY KEY, age_group TEXT, plan_type TEXT, signup_date DATE)")
cur.execute("CREATE TABLE claims(claim_id INTEGER PRIMARY KEY, member_id INTEGER, category TEXT, care_date DATE, reimbursement_date DATE, billed_amount REAL, reimbursed_amount REAL, FOREIGN KEY (member_id) REFERENCES members(member_id))")

#Init

age_groups= ["18-25", "26-35", "36-49", "50-64", "65+"]
plan_types = ["Basic","Standard","Premium"]
start_date = date(2019, 5, 12)
end_date = date(2026, 12, 31)            # fixed in the code, not date.today()
total_days = (end_date - start_date).days   # number of days between the two dates

start_care_date= date(2026, 1, 1)
end_care_date= date(2026, 12, 31)

#categories dictionnary
categories = {
    "GP":{
        "billed_range": (25, 35),
        "delay_range": (3, 10),
        "rate_range": (40, 60),
    },
    "Dental": {
        "billed_range": (55, 180),
        "delay_range": (5, 15),
        "rate_range": (20, 30),
    },
    "Optical":{
        "billed_range": (75, 220),
        "delay_range": (5, 7),
        "rate_range": (20, 40),
    },
    "Physio":{
        "billed_range": (35, 65),
        "delay_range": (15, 20),
        "rate_range": (30, 70),
    },
    "Pharmacy":{
        "billed_range": (10, 25),
        "delay_range": (1, 5),
        "rate_range": (60, 100),
    }
}


#Members 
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

# print(cur.execute("SELECT COUNT(*) FROM members").fetchone())
# print(cur.execute("SELECT * FROM members LIMIT 5").fetchall())
# print(cur.execute("SELECT plan_type, COUNT(*) FROM members GROUP BY plan_type").fetchall())

#Claim

cur.execute("SELECT member_id, plan_type, signup_date FROM members")
res_rows = cur.fetchall()

claims=[]
category_name=list(categories.keys())

for i in range (1500):

    member_id,plan,date_sign=random.choice(res_rows)

    signup_date = date.fromisoformat(date_sign)

    
    category=random.choice(category_name)

    first_possible_date = max(start_care_date,signup_date)
    days_remaining = (end_care_date-first_possible_date).days
    gap = random.randint(0,days_remaining)
    care_date = first_possible_date +  timedelta(days=gap)
    
    # print("first_possible_date:", first_possible_date)
    # print("days_remaining:", days_remaining)
    # print("gap:", gap)
    # print("care_date:", care_date)

    # print(care_date >= first_possible_date)   # doit afficher True
    # print(care_date <= end_care_date)         # doit afficher True

    delay_low, delay_high =categories[category]["delay_range"]
    delay=random.randint(delay_low, delay_high)
    reimbursement_date = care_date + timedelta(days=delay)
    care_date = care_date.isoformat()
    reimbursement_date = reimbursement_date.isoformat()
    # print(category, delay, care_date, reimbursement_date)
    # print((reimbursement_date - care_date).days == delay)   # doit afficher True


    billed_low,billed_high=categories[category]["billed_range"]
    billed_amount=round(random.uniform(billed_low,billed_high),2)

    rate_low,rate_high= categories[category]["rate_range"]
    reimbursed_amount = round(billed_amount*(random.randint(rate_low,rate_high))/100,2)

    claims.append((member_id, category, care_date, reimbursement_date, billed_amount, reimbursed_amount))

#~2% dirty rows
nb_el = len(claims)
dirty_count = int(nb_el * 0.02)        # 2 % de 1500 = 30
dirty_positions = random.sample(range(nb_el), dirty_count)

typo_categories = ["Dentil", "Phrmacy", "Phisio", "Opticale", "General practicionner"]

for i, p in enumerate(dirty_positions):
    row = list(claims[p])
    error_type = i % 6

    if error_type == 0:                # facturé négatif
        row[4] = -20
    elif error_type == 1:              # remboursé manquant
        row[5] = None
    elif error_type == 2:              # remboursé > facturé
        row[5] = 420
    elif error_type == 3:              # facturé trop élevé
        row[4] = 300
    elif error_type == 4:              # catégorie avec faute de frappe
        row[1] = random.choice(typo_categories)
    else:                              # remboursement trop long
        care = date.fromisoformat(row[2])                    # texte -> date
        row[3] = (care + timedelta(days=45)).isoformat()     # +45 jours -> texte

    claims[p] = tuple(row)

cur.executemany ("INSERT INTO claims(member_id, category, care_date, reimbursement_date, billed_amount, reimbursed_amount) VALUES(?,?,?,?,?,?)",claims) 
con.commit()

# print(cur.execute("SELECT COUNT(*) FROM claims").fetchone())
# print(cur.execute("SELECT * FROM claims LIMIT 5").fetchall())
# print(cur.execute("""
#     SELECT COUNT(*)
#     FROM claims
#     JOIN members ON claims.member_id = members.member_id
#     WHERE claims.care_date < members.signup_date
# """).fetchone())

# print("Facturé négatif :", cur.execute(
#     "SELECT COUNT(*) FROM claims WHERE billed_amount < 0").fetchone())

# print("Remboursé manquant :", cur.execute(
#     "SELECT COUNT(*) FROM claims WHERE reimbursed_amount IS NULL").fetchone())

# print("Facturé trop élevé :", cur.execute(
#     "SELECT COUNT(*) FROM claims WHERE billed_amount > 220").fetchone())

# print("Remboursé > facturé :", cur.execute(
#     "SELECT COUNT(*) FROM claims WHERE reimbursed_amount > billed_amount").fetchone())

# print("Catégorie inconnue :", cur.execute(
#     """SELECT COUNT(*) FROM claims
#        WHERE category NOT IN ('GP','Dental','Optical','Physio','Pharmacy')""").fetchone())

# print("Remboursement trop long :", cur.execute(
#     """SELECT COUNT(*) FROM claims
#        WHERE julianday(reimbursement_date) - julianday(care_date) > 20""").fetchone())

# rows = cur.execute("""
#     SELECT category,
#            COUNT(*),
#            AVG(billed_amount),
#            AVG(julianday(reimbursement_date) - julianday(care_date))
#     FROM claims
#     GROUP BY category
# """).fetchall()

# for row in rows:
#     print(row)
#close connection
con.close()