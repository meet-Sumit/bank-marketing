USE bank_campaign;

-- Fail the load on invalid mappings. Keep unknown labels and negative balances.
SELECT COUNT(*) AS invalid_rows FROM outreach
WHERE (pdays=-1) <> (previous=0) OR subscribed<>(y='yes')
OR excess_5<>GREATEST(campaign-5,0) OR duration<0 OR day NOT BETWEEN 1 AND 31;

SELECT COUNT(*) AS records_n, COUNT(DISTINCT record_id) AS keys_n,
 SUM(campaign) AS contacts, SUM(subscribed) AS successes,
 SUM(excess_5) AS above_five FROM outreach;

-- Q01 What is the operating baseline?
SELECT COUNT(*) n,SUM(campaign) attempts,SUM(subscribed) wins,SUM(1-subscribed) unsuccessful,AVG(subscribed) response
 FROM outreach;

-- Q02 How much work per outcome?
SELECT AVG(campaign) intensity,SUM(campaign)/NULLIF(SUM(subscribed),0) per_win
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
 ORDER BY attempts DESC;

-- Q05 How concentrated is workload?
SELECT frequency,SUM(campaign) attempts,100*SUM(campaign)/SUM(SUM(campaign)) OVER() share_pct
 FROM outreach
 GROUP BY frequency
 ORDER BY attempts DESC;

-- Q06 Which jobs contribute most wins?
SELECT job,SUM(subscribed) wins,COUNT(*) n
 FROM outreach
 GROUP BY job
 ORDER BY wins DESC,job;

-- Q07 How does education relate to response?
SELECT education,COUNT(*) n,AVG(subscribed) response
 FROM outreach
 GROUP BY education
 ORDER BY response DESC;

-- Q08 What is age representation within bands?
SELECT age_group,frequency,COUNT(*) n,COUNT(*)/SUM(COUNT(*)) OVER(PARTITION BY frequency) mix
 FROM outreach
 GROUP BY age_group,frequency
 ORDER BY frequency,n DESC;

-- Q09 How much exposure has negative balance?
SELECT loan_status,COUNT(*) n,SUM(subscribed) wins
 FROM outreach
 WHERE balance<0
 GROUP BY loan_status
 ORDER BY n DESC;

-- Q10 Which balance bands differ from baseline?
SELECT balance_group,AVG(subscribed)-(SELECT AVG(subscribed)
 FROM outreach) gap
 FROM outreach
 GROUP BY balance_group
 ORDER BY gap DESC;

-- Q11 Which months have more rows than average?
WITH m AS (SELECT month_name,COUNT(*) n,AVG(subscribed) response
 FROM outreach
 GROUP BY month_name) SELECT *
 FROM m
 WHERE n>(SELECT AVG(n)
 FROM m)
 ORDER BY n DESC;

-- Q12 How do adjacent month labels compare?
WITH m AS (SELECT month_num,AVG(subscribed) r
 FROM outreach
 GROUP BY month_num) SELECT month_num,r,r-LAG(r) OVER(ORDER BY month_num) delta
 FROM m
 ORDER BY month_num;

-- Q13 Where is channel missingness concentrated?
SELECT month_name,COUNT(*) n,SUM(contact='unknown') unavailable
 FROM outreach
 GROUP BY month_name
 ORDER BY unavailable DESC;

-- Q14 How do channels rank within frequency?
WITH g AS (SELECT frequency,contact,AVG(subscribed) r,COUNT(*) n
 FROM outreach
 GROUP BY frequency,contact) SELECT g.*,DENSE_RANK() OVER(PARTITION BY frequency
 ORDER BY r DESC) pos
 FROM g
 ORDER BY frequency,pos;

-- Q15 How often is final duration zero?
SELECT y,COUNT(*) n
 FROM outreach
 WHERE duration=0
 GROUP BY y
 ORDER BY y;

-- Q16 How does prior outcome relate to response?
SELECT history,COUNT(*) n,SUM(subscribed) wins,AVG(subscribed) response
 FROM outreach
 GROUP BY history
 ORDER BY response DESC;

-- Q17 How often is prior outcome unknown despite contact?
SELECT COUNT(*) n,SUM(subscribed) wins
 FROM outreach
 WHERE previous>0 AND poutcome='unknown';

-- Q18 Does elapsed time distinguish recontacts?
SELECT CASE WHEN pdays<=90 THEN '0-90' WHEN pdays<=180 THEN '91-180' ELSE '181+' END age_days,COUNT(*) n,AVG(subscribed) response
 FROM outreach
 WHERE pdays>=0
 GROUP BY age_days
 ORDER BY n DESC;

-- Q19 Which previous outcomes carry repeat work?
SELECT history,SUM(campaign) attempts,AVG(previous) prior_mean
 FROM outreach
 WHERE previous>0
 GROUP BY history
 ORDER BY attempts DESC;

-- Q20 How does prior success vary by channel?
SELECT contact,COUNT(*) n,AVG(subscribed) response
 FROM outreach
 WHERE history='success'
 GROUP BY contact
 ORDER BY n DESC;

-- Q21 What share of wins comes from each band?
SELECT frequency,SUM(subscribed) wins,SUM(subscribed)/SUM(SUM(subscribed)) OVER() mix
 FROM outreach
 GROUP BY frequency
 ORDER BY frequency;

-- Q22 Where does cumulative volume pass half?
WITH g AS (SELECT campaign,COUNT(*) n
 FROM outreach
 GROUP BY campaign), h AS (SELECT campaign,SUM(n) OVER(ORDER BY campaign)/SUM(n) OVER() portion
 FROM g) SELECT MIN(campaign) median_attempts
 FROM h
 WHERE portion>=0.5;

-- Q23 How does yield vary with exact attempt count?
SELECT campaign,COUNT(*) n,AVG(subscribed) response
 FROM outreach
 GROUP BY campaign
 HAVING COUNT(*)>=100
 ORDER BY campaign;

-- Q24 Which channels carry excess over five?
SELECT contact,SUM(excess_5) excess,SUM(excess_5)/SUM(campaign) portion
 FROM outreach
 GROUP BY contact
 ORDER BY excess DESC;

-- Q25 Which loan groups carry high frequency?
SELECT loan_status,COUNT(*) n,AVG(campaign>=6) high_share
 FROM outreach
 GROUP BY loan_status
 ORDER BY high_share DESC;

-- Q26 How do candidate limits compare?
SELECT k,SUM(campaign>k) affected,SUM(IF(campaign>k,subscribed,0)) wins,SUM(GREATEST(campaign-k,0)) excess,SUM(GREATEST(campaign-k,0))/SUM(campaign) portion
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
 ORDER BY excess DESC;

-- Q29 Which history bands expose wins at five?
SELECT history,SUM(subscribed) wins,SUM(excess_5) excess
 FROM outreach
 WHERE campaign>5
 GROUP BY history
 ORDER BY wins DESC,history;

-- Q30 How does response compare across affected cohorts?
SELECT k,COUNT(*) n,AVG(subscribed) response
 FROM limits_k
 JOIN outreach ON campaign>k
 GROUP BY k
 ORDER BY k;
