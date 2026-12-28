-- name: yearly
-- Indicators per year, keeping only years with at least 360 days of temperature data
SELECT CAST(substr(date, 1, 4) AS INTEGER)            AS year,
       AVG(t_mean)                                    AS mean_temp,
       SUM(t_max >= 25)                               AS summer_days,
       SUM(t_max >= 30)                               AS hot_days,
       SUM(t_min < 0)                                 AS frost_days,
       CASE WHEN COUNT(rain) >= 360 THEN SUM(rain) END AS rain_mm
FROM daily
GROUP BY year
HAVING MIN(COUNT(t_mean), COUNT(t_max), COUNT(t_min)) >= 360
ORDER BY year;

-- name: warmest_years
-- Rank years by mean temperature since the station moved to the airport
WITH yearly AS (
    SELECT CAST(substr(date, 1, 4) AS INTEGER) AS year, AVG(t_mean) AS mean_temp
    FROM daily
    WHERE date >= '1950-01-01'
    GROUP BY year
)
SELECT RANK() OVER (ORDER BY mean_temp DESC) AS place, year, ROUND(mean_temp, 2) AS mean_temp
FROM yearly
ORDER BY place
LIMIT 10;

-- name: longest_hot_spells
-- Consecutive days of 30 C or more. Within a run, date minus row number is constant.
WITH hot AS (
    SELECT date, julianday(date) - ROW_NUMBER() OVER (ORDER BY date) AS run
    FROM daily
    WHERE t_max >= 30 AND date >= '1950-01-01'
)
SELECT MIN(date) AS first_day, MAX(date) AS last_day, COUNT(*) AS days
FROM hot
GROUP BY run
ORDER BY days DESC, first_day
LIMIT 5;
