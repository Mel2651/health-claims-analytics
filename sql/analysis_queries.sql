-- Query 1: What is the total billed amount, total reimbursed amount and average
--          billed amount per care category?
-- Query 2: What is the average reimbursement delay (in days) per care category?
-- Query 3: What is the running total of reimbursements per member over time?
-- Query 4: What are the top 3 most expensive care categories for each plan type?
-- Query 5: How does the monthly reimbursed amount evolve, and how does it
--          change compared with the previous month?

-- The following queries cover the year 2026


--Query 1

SELECT category, round(SUM(billed_amount),2) AS total_billed_amount , round(SUM (reimbursed_amount),2) AS total_reimbursed_amount, round(AVG (billed_amount),2) AS average_billed_amount
FROM claims_clean
WHERE care_date BETWEEN '2026-01-01' AND '2026-12-31'
GROUP BY category;

--Query 2

SELECT category, round(AVG(julianday(reimbursement_date) - julianday(care_date)),2) AS average_delay_days
FROM claims_clean 
WHERE care_date BETWEEN '2026-01-01' AND '2026-12-31'
GROUP BY category 
ORDER BY average_delay_days DESC;

--Query 3

SELECT claim_id, member_id,reimbursed_amount,round(SUM(reimbursed_amount) OVER (PARTITION BY member_id ORDER BY reimbursement_date, claim_id),2) AS running_total_reimbursements,reimbursement_date
FROM claims_clean
WHERE reimbursement_date BETWEEN '2026-01-01' AND '2026-12-31'
ORDER BY member_id,reimbursement_date,claim_id ;

--Query 4

SELECT plan_type, category, total_billed, rank_in_plan
FROM (
    SELECT m.plan_type, c.category,
           ROUND(SUM(c.billed_amount), 2) AS total_billed,
           RANK() OVER (PARTITION BY m.plan_type ORDER BY SUM(c.billed_amount) DESC) AS rank_in_plan
    FROM claims_clean c JOIN members m ON c.member_id = m.member_id
    GROUP BY m.plan_type, c.category
)
WHERE rank_in_plan <= 3
ORDER BY plan_type, rank_in_plan;


--Query 5
--Grouped by reimbursement_date, so January 2027 payments are included
SELECT reimbursement_months, sum_reimbursed_amount, prev_reimbursement_amount, monthly_change
FROM (
    SELECT  strftime('%Y-%m', reimbursement_date) AS reimbursement_months, ROUND(SUM(reimbursed_amount),2) AS sum_reimbursed_amount,
        LAG (ROUND(SUM(reimbursed_amount),2),1) OVER (ORDER BY strftime('%Y-%m', reimbursement_date)) AS prev_reimbursement_amount, 
        ROUND(SUM(reimbursed_amount) - LAG(SUM(reimbursed_amount), 1) OVER (ORDER BY strftime('%Y-%m', reimbursement_date)), 2) AS monthly_change
    FROM claims_clean
    GROUP BY reimbursement_months
)
ORDER BY reimbursement_months;