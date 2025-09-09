-- Example analytics queries

-- 1) Last 10 days of portfolio gold
SELECT * FROM gold.portfolio ORDER BY date DESC LIMIT 10;

-- 2) Top 5 volatile days per ticker (21-day rolling)
SELECT ticker, date, roll_vol_21
FROM silver.prices
QUALIFY ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY roll_vol_21 DESC) <= 5
ORDER BY ticker, roll_vol_21 DESC;

-- 3) Daily factor sample
SELECT date, ticker, close, log_return
FROM gold.daily_factors
WHERE date >= DATE '2023-01-01'
ORDER BY date DESC
LIMIT 20;
