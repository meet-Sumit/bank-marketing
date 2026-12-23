CREATE DATABASE IF NOT EXISTS bank_campaign CHARACTER SET utf8mb4;
USE bank_campaign;
CREATE TABLE IF NOT EXISTS calendar_month (
 month_num TINYINT PRIMARY KEY CHECK (month_num BETWEEN 1 AND 12),
 label CHAR(3) UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS observation (
 `record_id` INT NOT NULL,
 `age` INT NOT NULL,
 `job` VARCHAR(32) NOT NULL,
 `marital` VARCHAR(32) NOT NULL,
 `education` VARCHAR(32) NOT NULL,
 `default` VARCHAR(32) NOT NULL,
 `balance` INT NOT NULL,
 `housing` VARCHAR(32) NOT NULL,
 `loan` VARCHAR(32) NOT NULL,
 `contact` VARCHAR(32) NOT NULL,
 `day` INT NOT NULL,
 `duration` INT NOT NULL,
 `campaign` INT NOT NULL,
 `pdays` INT NOT NULL,
 `previous` INT NOT NULL,
 `poutcome` VARCHAR(32) NOT NULL,
 `y` VARCHAR(32) NOT NULL,
 `age_group` VARCHAR(32) NOT NULL,
 `balance_group` VARCHAR(32) NOT NULL,
 `frequency` VARCHAR(32) NOT NULL,
 `subscribed` INT NOT NULL,
 `prior` VARCHAR(32) NOT NULL,
 `history` VARCHAR(32) NOT NULL,
 `loan_status` VARCHAR(32) NOT NULL,
 `month_num` TINYINT NOT NULL,
 `excess_3` INT NOT NULL,
 `excess_4` INT NOT NULL,
 `excess_5` INT NOT NULL,
 `excess_6` INT NOT NULL,
 `excess_7` INT NOT NULL,
 PRIMARY KEY(record_id),
 FOREIGN KEY(month_num) REFERENCES calendar_month(month_num),
 INDEX ix_attempts(campaign),
 INDEX ix_prior_attempts(prior,campaign),
 CHECK (duration>=0 AND previous>=0 AND day BETWEEN 1 AND 31 AND age>=18),
 CHECK ((pdays=-1)=(previous=0) AND prior=IF(previous=0,'none','prior')),
 CHECK (y IN ('yes','no') AND subscribed=(y='yes')),
 CHECK (excess_3=GREATEST(campaign-3,0) AND excess_4=GREATEST(campaign-4,0)
    AND excess_5=GREATEST(campaign-5,0) AND excess_6=GREATEST(campaign-6,0)
    AND excess_7=GREATEST(campaign-7,0)),
 CHECK (campaign >= 1 AND subscribed IN (0,1) AND pdays >= -1)
);

CREATE OR REPLACE VIEW outreach AS
SELECT o.*, m.label AS month_name
FROM observation o JOIN calendar_month m ON o.month_num=m.month_num;
CREATE OR REPLACE VIEW limits_k AS
SELECT 3 AS k UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7;
