-- 1. Executive UAE Territory Summary by Emirate
SELECT * FROM vw_executive_emirate_summary;

-- 2. Competitor GDS Displacement Opportunity (Sabre vs. Travelport vs. Multi-GDS)
SELECT
    primary_gds,
    COUNT(*) AS agency_count,
    SUM(monthly_air_segments) AS total_monthly_segments,
    ROUND(AVG(conversion_propensity_pct), 1) AS avg_conversion_propensity_pct,
    ROUND(SUM(total_annual_value_lift_aed), 2) AS total_opportunity_aed
FROM scored_uae_agencies
WHERE primary_gds != 'Amadeus'
GROUP BY primary_gds
ORDER BY total_opportunity_aed DESC;

-- 3. Priority Tier Portfolio Breakdown (Acquisition + Expansion + Retention)
SELECT
    priority_tier,
    COUNT(*) AS accounts,
    SUM(monthly_air_segments) AS monthly_segments,
    ROUND(SUM(annual_amadeus_incentive_aed), 2) AS annual_incentives_aed,
    ROUND(SUM(annual_automation_savings_aed), 2) AS annual_automation_savings_aed,
    ROUND(SUM(total_annual_value_lift_aed), 2) AS total_value_lift_aed
FROM scored_uae_agencies
GROUP BY priority_tier
ORDER BY total_value_lift_aed DESC;

-- 4. Top 50 Platinum Acquisition Targets
SELECT * FROM vw_top_50_acquisition_targets;

-- 5. High-Priority Retention Shield Watchlist
SELECT * FROM vw_retention_watch_accounts
LIMIT 25;
