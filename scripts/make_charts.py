import pandas as pd
import sqlite3
import matplotlib.pyplot as plt


#Connect db
con = sqlite3.connect("health_claims.db")

df_cost=pd.read_sql("""SELECT category, round(SUM(billed_amount),2) AS total_billed_amount , 
                round(SUM (reimbursed_amount),2) AS total_reimbursed_amount
                FROM claims_clean
                WHERE care_date BETWEEN '2026-01-01' AND '2026-12-31'
                GROUP BY category
                ORDER BY total_reimbursed_amount DESC""",con)

cost_by_category = df_cost.plot.bar(x="category", y="total_reimbursed_amount", legend=False, rot=0)
cost_by_category.set_title("Total reimbursed amount by category (2026)")
cost_by_category.set_xlabel("Category")
cost_by_category.set_ylabel("Total reimbursed (€)")
plt.tight_layout()
# plt.savefig("images/cost_by_category.png")


df_delay=pd.read_sql("""SELECT category, round(AVG(julianday(reimbursement_date) - julianday(care_date)),2) AS average_delay_days
                    FROM claims_clean 
                    WHERE care_date BETWEEN '2026-01-01' AND '2026-12-31'
                    GROUP BY category 
                    ORDER BY average_delay_days DESC""",con)

delay_chart= df_delay.plot.bar(x="category", y="average_delay_days", legend=False, rot=0)
delay_chart.set_title("Average reimbursement delay by category (2026)")
delay_chart.set_xlabel("Category")
delay_chart.set_ylabel("Average delay (days)")
plt.tight_layout()
plt.savefig("images/reimbursement_delay.png")


df_monthly=pd.read_sql("""SELECT reimbursement_months, sum_reimbursed_amount, prev_reimbursement_amount, monthly_change
                    FROM (
                        SELECT  strftime('%Y-%m', reimbursement_date) AS reimbursement_months, ROUND(SUM(reimbursed_amount),2) AS sum_reimbursed_amount,
                            LAG (ROUND(SUM(reimbursed_amount),2),1) OVER (ORDER BY strftime('%Y-%m', reimbursement_date)) AS prev_reimbursement_amount, 
                            ROUND(SUM(reimbursed_amount) - LAG(SUM(reimbursed_amount), 1) OVER (ORDER BY strftime('%Y-%m', reimbursement_date)), 2) AS monthly_change
                        FROM claims_clean
                        GROUP BY reimbursement_months
                    )
                    ORDER BY reimbursement_months;""",con)

monthly_chart= df_monthly.plot(x="reimbursement_months", y="sum_reimbursed_amount", legend=False, kind='line')
monthly_chart.set_title("Monthly reimbursed amount (2026-2027)")
monthly_chart.set_xlabel("Month")
monthly_chart.set_ylabel("Total reimbursed (€)")
plt.tight_layout()
plt.savefig("images/monthly_trend.png")
# plt.show()

#close connection
con.close()