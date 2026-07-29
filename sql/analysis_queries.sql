-- Dubai Business Landscape — SQL Analysis
-- Run against data/processed/dubai_business.db
-- Tables: licenses (one row per license), license_activities (license<->activity link,
--         many rows per license), activities (activity code -> sector lookup)

-- ============================================================
-- 1. Which years had the most new business formation
-- ============================================================
SELECT
    issue_year,
    COUNT(*) AS new_licenses,
    LAG(COUNT(*)) OVER (ORDER BY issue_year) AS prev_year_licenses,
    ROUND(
        100.0 * (COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY issue_year))
        / NULLIF(LAG(COUNT(*)) OVER (ORDER BY issue_year), 0), 1
    ) AS yoy_growth_pct
FROM licenses
WHERE issue_year BETWEEN 2010 AND 2024
GROUP BY issue_year
ORDER BY new_licenses DESC;


-- ============================================================
-- 2. License type distribution and how the mix shifted over time
-- ============================================================
SELECT
    issue_year,
    license_type,
    COUNT(*) AS licenses_issued,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY issue_year), 1) AS pct_of_year
FROM licenses
WHERE issue_year BETWEEN 2015 AND 2024
GROUP BY issue_year, license_type
ORDER BY issue_year, license_type;


-- ============================================================
-- 3. Top 10 fastest-growing business sectors (YoY, most recent full year: 2024 vs 2023)
--    "New licenses in a sector" = distinct licenses that had an activity added
--    in that sector that year (license_activities.add_year).
-- ============================================================
WITH sector_yearly AS (
    SELECT
        a.activity_category_en AS sector,
        la.add_year AS year,
        COUNT(DISTINCT la.license_number) AS new_licenses
    FROM license_activities la
    JOIN activities a ON a.activity_code = la.activity_code
    WHERE la.add_year BETWEEN 2015 AND 2024
    GROUP BY a.activity_category_en, la.add_year
),
sector_growth AS (
    SELECT
        sector,
        year,
        new_licenses,
        LAG(new_licenses) OVER (PARTITION BY sector ORDER BY year) AS prev_year_licenses,
        ROUND(
            100.0 * (new_licenses - LAG(new_licenses) OVER (PARTITION BY sector ORDER BY year))
            / NULLIF(LAG(new_licenses) OVER (PARTITION BY sector ORDER BY year), 0), 1
        ) AS yoy_growth_pct
    FROM sector_yearly
)
SELECT
    sector,
    prev_year_licenses AS licenses_2023,
    new_licenses AS licenses_2024,
    yoy_growth_pct,
    RANK() OVER (ORDER BY yoy_growth_pct DESC) AS growth_rank
FROM sector_growth
WHERE year = 2024
  AND prev_year_licenses >= 100   -- ignore tiny sectors where % swings are noise
ORDER BY growth_rank
LIMIT 10;


-- ============================================================
-- 4. Sector growth over a longer window: 2019 -> 2024 (5-year change), ranked
-- ============================================================
WITH sector_yearly AS (
    SELECT
        a.activity_category_en AS sector,
        la.add_year AS year,
        COUNT(DISTINCT la.license_number) AS new_licenses
    FROM license_activities la
    JOIN activities a ON a.activity_code = la.activity_code
    WHERE la.add_year IN (2019, 2024)
    GROUP BY a.activity_category_en, la.add_year
),
pivoted AS (
    SELECT
        sector,
        SUM(CASE WHEN year = 2019 THEN new_licenses ELSE 0 END) AS licenses_2019,
        SUM(CASE WHEN year = 2024 THEN new_licenses ELSE 0 END) AS licenses_2024
    FROM sector_yearly
    GROUP BY sector
)
SELECT
    sector,
    licenses_2019,
    licenses_2024,
    ROUND(100.0 * (licenses_2024 - licenses_2019) / NULLIF(licenses_2019, 0), 1) AS five_yr_growth_pct,
    RANK() OVER (ORDER BY 1.0 * (licenses_2024 - licenses_2019) / NULLIF(licenses_2019, 0) DESC) AS growth_rank
FROM pivoted
WHERE licenses_2019 >= 100
ORDER BY growth_rank
LIMIT 10;


-- ============================================================
-- 5. Survival rate by sector: active vs. inactive/expired share
--    (sector = each license's primary/first-registered activity category)
-- ============================================================
WITH sector_status AS (
    SELECT
        primary_activity_category AS sector,
        COUNT(*) AS total_licenses,
        SUM(is_active) AS active_licenses
    FROM licenses
    WHERE primary_activity_category IS NOT NULL
    GROUP BY primary_activity_category
    HAVING COUNT(*) >= 500   -- ignore tiny sectors
)
SELECT
    sector,
    total_licenses,
    active_licenses,
    ROUND(100.0 * active_licenses / total_licenses, 1) AS survival_rate_pct,
    RANK() OVER (ORDER BY 1.0 * active_licenses / total_licenses DESC) AS survival_rank
FROM sector_status
ORDER BY survival_rate_pct DESC;


-- ============================================================
-- 6. Survival rate by issue-year cohort — "of licenses issued in year X,
--    what % are still active today?"
-- ============================================================
SELECT
    issue_year,
    COUNT(*) AS total_licenses,
    SUM(is_active) AS still_active,
    ROUND(100.0 * SUM(is_active) / COUNT(*), 1) AS active_pct
FROM licenses
WHERE issue_year BETWEEN 2010 AND 2024
GROUP BY issue_year
ORDER BY issue_year;
