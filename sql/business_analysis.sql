USE bank_campaign;

-- Fail the load on invalid mappings. Keep unknown labels and negative balances.
SELECT COUNT(*) AS invalid_rows FROM outreach
WHERE (pdays=-1) <> (previous=0) OR subscribed<>(y='yes')
OR excess_3<>GREATEST(campaign-3,0)
OR excess_4<>GREATEST(campaign-4,0)
OR excess_5<>GREATEST(campaign-5,0)
OR excess_6<>GREATEST(campaign-6,0)
OR excess_7<>GREATEST(campaign-7,0)
OR duration<0 OR day NOT BETWEEN 1 AND 31;

SELECT COUNT(*) AS records_n, COUNT(DISTINCT record_id) AS keys_n,
 SUM(campaign) AS contacts, SUM(subscribed) AS successes,
 SUM(excess_5) AS above_five FROM outreach;

-- Q01 What is the operating baseline?
SELECT COUNT(*) n,SUM(campaign) attempts,SUM(subscribed) wins,SUM(1-subscribed) unsuccessful,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM outreach;

-- Q02 How much work per outcome?
SELECT AVG(CAST((campaign) AS DECIMAL(20,8))) intensity,1.0 * CAST(SUM(campaign) AS DECIMAL(24,8)) / NULLIF(SUM(subscribed),0) per_win
 FROM outreach;

-- Q03 Where is the attempt tail?
SELECT campaign,COUNT(*) n,SUM(campaign) attempts
 FROM outreach
 GROUP BY campaign
 ORDER BY campaign DESC;

-- Q04 What workload has no observed subscription?
SELECT frequency,SUM(campaign) attempts
 FROM outreach
 WHERE subscribed=0
 GROUP BY frequency
 ORDER BY attempts DESC,frequency;

-- Q05 How concentrated is workload?
SELECT frequency,SUM(campaign) attempts,1.0 * 100*CAST(SUM(campaign) AS DECIMAL(24,8)) / SUM(SUM(campaign)) OVER() share_pct
 FROM outreach
 GROUP BY frequency
 ORDER BY attempts DESC,frequency;

-- Q06 Which jobs contribute most wins?
SELECT job,SUM(subscribed) wins,COUNT(*) n
 FROM outreach
 GROUP BY job
 ORDER BY wins DESC,job;

-- Q07 How does education relate to response?
SELECT education,COUNT(*) n,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM outreach
 GROUP BY education
 ORDER BY response DESC,education;

-- Q08 What is age representation within bands?
SELECT age_group,frequency,COUNT(*) n,1.0 * CAST(COUNT(*) AS DECIMAL(24,8)) / SUM(COUNT(*)) OVER(PARTITION BY frequency) mix
 FROM outreach
 GROUP BY age_group,frequency
 ORDER BY frequency,n DESC,age_group;

-- Q09 How much exposure has negative balance?
SELECT loan_status,COUNT(*) n,SUM(subscribed) wins
 FROM outreach
 WHERE balance<0
 GROUP BY loan_status
 ORDER BY n DESC,loan_status;

-- Q10 Which balance bands differ from baseline?
SELECT balance_group,AVG(CAST((subscribed) AS DECIMAL(20,8)))-(SELECT AVG(CAST((subscribed) AS DECIMAL(20,8)))
 FROM outreach) gap
 FROM outreach
 GROUP BY balance_group
 ORDER BY gap DESC,balance_group;

-- Q11 Which months have more rows than average?
WITH m AS (SELECT month_name,COUNT(*) n,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM outreach
 GROUP BY month_name) SELECT *
 FROM m
 WHERE n>(SELECT AVG(n)
 FROM m)
 ORDER BY n DESC,month_name;

-- Q12 How do caps compare within previous-contact groups at 50% avoidance, 25% loss and value 100?
WITH exposure AS (
 SELECT prior,k,SUM(campaign>k) affected,SUM(IF(campaign>k,subscribed,0)) wins,
        SUM(GREATEST(campaign-k,0)) excess
 FROM outreach CROSS JOIN limits_k GROUP BY prior,k
), priced AS (
 SELECT *, 25*wins opportunity, .5*excess-25*wins net,
        2.00000000*excess / NULLIF(wins,0) break_even FROM exposure
)
SELECT *,net-LAG(net) OVER(PARTITION BY prior ORDER BY k) marginal
 FROM priced ORDER BY prior,k;

-- Q13 Where is channel missingness concentrated?
SELECT month_name,COUNT(*) n,SUM(contact='unknown') unavailable
 FROM outreach
 GROUP BY month_name
 ORDER BY unavailable DESC,month_name;

-- Q14 How do channels rank within frequency?
WITH g AS (SELECT frequency,contact,AVG(CAST((subscribed) AS DECIMAL(20,8))) r,COUNT(*) n
 FROM outreach
 GROUP BY frequency,contact) SELECT g.*,DENSE_RANK() OVER(PARTITION BY frequency
 ORDER BY r DESC) pos
 FROM g
 ORDER BY frequency,pos,contact;

-- Q15 How often is final duration zero?
SELECT y,COUNT(*) n
 FROM outreach
 WHERE duration=0
 GROUP BY y
 ORDER BY y;

-- Q16 How does prior outcome relate to response?
SELECT history,COUNT(*) n,SUM(subscribed) wins,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM outreach
 GROUP BY history
 ORDER BY response DESC,history;

-- Q17 How often is prior outcome unknown despite contact?
SELECT COUNT(*) n,SUM(subscribed) wins
 FROM outreach
 WHERE previous>0 AND poutcome='unknown';

-- Q18 Does elapsed time distinguish recontacts?
SELECT CASE WHEN pdays<=90 THEN '0-90' WHEN pdays<=180 THEN '91-180' ELSE '181+' END age_days,COUNT(*) n,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM outreach
 WHERE pdays>=0
 GROUP BY age_days
 ORDER BY n DESC,age_days;

-- Q19 Which previous outcomes carry repeat work?
SELECT history,SUM(campaign) attempts,AVG(CAST((previous) AS DECIMAL(20,8))) prior_mean
 FROM outreach
 WHERE previous>0
 GROUP BY history
 ORDER BY attempts DESC,history;

-- Q20 How does current response vary by channel among previously successful observations?
SELECT contact,COUNT(*) n,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM outreach
 WHERE history='success'
 GROUP BY contact
 ORDER BY n DESC,contact;

-- Q21 What share of wins comes from each band?
SELECT frequency,SUM(subscribed) wins,1.0 * CAST(SUM(subscribed) AS DECIMAL(24,8)) / SUM(SUM(subscribed)) OVER() mix
 FROM outreach
 GROUP BY frequency
 ORDER BY frequency;

-- Q22 What is the median for odd or even row counts?
WITH ordered AS (
 SELECT campaign,ROW_NUMBER() OVER(ORDER BY campaign,record_id) rn,COUNT(*) OVER() n
 FROM outreach
)
SELECT AVG(CAST((campaign) AS DECIMAL(20,8))) median_attempts FROM ordered
 WHERE rn IN ((n+1) DIV 2,(n+2) DIV 2);

-- Q23 How does yield vary with exact attempt count?
SELECT campaign,COUNT(*) n,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM outreach
 GROUP BY campaign
 HAVING COUNT(*)>=100
 ORDER BY campaign;

-- Q24 Which channels carry excess over five?
SELECT contact,SUM(excess_5) excess,1.0 * CAST(SUM(excess_5) AS DECIMAL(24,8)) / NULLIF(SUM(campaign),0) portion
 FROM outreach
 GROUP BY contact
 ORDER BY excess DESC,contact;

-- Q25 Which loan groups carry high frequency?
SELECT loan_status,COUNT(*) n,AVG(CAST((campaign>=6) AS DECIMAL(20,8))) high_share
 FROM outreach
 GROUP BY loan_status
 ORDER BY high_share DESC,loan_status;

-- Q26 How do candidate limits compare?
SELECT k,SUM(campaign>k) affected,SUM(IF(campaign>k,subscribed,0)) wins,SUM(GREATEST(campaign-k,0)) excess,1.0 * CAST(SUM(GREATEST(campaign-k,0)) AS DECIMAL(24,8)) / NULLIF(SUM(campaign),0) portion
 FROM outreach CROSS
 JOIN limits_k
 GROUP BY k
 ORDER BY k;

-- Q27 What workload changes between neighboring limits?
WITH s AS (SELECT k,SUM(GREATEST(campaign-k,0)) e
 FROM outreach CROSS
 JOIN limits_k
 GROUP BY k) SELECT k,e,e-LEAD(e) OVER(ORDER BY k) step_down
 FROM s
 ORDER BY k;

-- Q28 Which months contribute excess above five?
SELECT m.label,SUM(o.excess_5) excess
 FROM observation o
 JOIN calendar_month m ON m.month_num=o.month_num
 GROUP BY m.label
 ORDER BY excess DESC,m.label;

-- Q29 Which history bands expose wins at five?
SELECT history,SUM(subscribed) wins,SUM(excess_5) excess
 FROM outreach
 WHERE campaign>5
 GROUP BY history
 ORDER BY wins DESC,history;

-- Q30 How does response compare across affected cohorts?
SELECT k,COUNT(*) n,AVG(CAST((subscribed) AS DECIMAL(20,8))) response
 FROM limits_k
 JOIN outreach ON campaign>k
 GROUP BY k
 ORDER BY k;
