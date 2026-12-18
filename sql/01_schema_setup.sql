DROP VIEW IF EXISTS vw_executive_emirate_summary;
DROP VIEW IF EXISTS vw_top_50_acquisition_targets;
DROP VIEW IF EXISTS vw_retention_watch_accounts;
DROP TABLE IF EXISTS scored_uae_agencies;

CREATE TABLE scored_uae_agencies (
    agency_id TEXT PRIMARY KEY,
    agency_name TEXT NOT NULL,
    emirate TEXT NOT NULL,
    district TEXT NOT NULL,
    iata_accredited INTEGER NOT NULL,
    business_focus TEXT NOT NULL,
    consultants_count INTEGER NOT NULL,
    primary_gds TEXT NOT NULL,
    monthly_air_segments INTEGER NOT NULL,
    corporate_share_pct REAL NOT NULL,
    ndc_enabled INTEGER NOT NULL,
    auto_reissue_adopted INTEGER NOT NULL,
    adm_leakage_aed REAL NOT NULL,
    digital_maturity_score REAL NOT NULL,
    contract_months_remaining INTEGER NOT NULL,
    amadeus_utilization_pct REAL NOT NULL,
    conversion_propensity_pct REAL NOT NULL,
    churn_risk_pct REAL NOT NULL,
    annual_amadeus_incentive_aed REAL NOT NULL,
    annual_automation_savings_aed REAL NOT NULL,
    total_annual_value_lift_aed REAL NOT NULL,
    priority_tier TEXT NOT NULL,
    recommended_play TEXT NOT NULL
);

CREATE VIEW vw_executive_emirate_summary AS
SELECT
    emirate,
    COUNT(*) AS total_agencies,
    SUM(monthly_air_segments) AS total_monthly_segments,
    SUM(CASE WHEN primary_gds != 'Amadeus' THEN 1 ELSE 0 END) AS whitespace_agencies,
    ROUND(AVG(conversion_propensity_pct), 1) AS avg_conversion_propensity_pct,
    ROUND(AVG(churn_risk_pct), 1) AS avg_churn_risk_pct,
    ROUND(SUM(total_annual_value_lift_aed), 2) AS total_annual_opportunity_aed
FROM scored_uae_agencies
GROUP BY emirate
ORDER BY total_annual_opportunity_aed DESC;

CREATE VIEW vw_top_50_acquisition_targets AS
SELECT
    agency_id,
    agency_name,
    emirate,
    district,
    primary_gds,
    monthly_air_segments,
    conversion_propensity_pct,
    total_annual_value_lift_aed,
    priority_tier,
    recommended_play
FROM scored_uae_agencies
WHERE primary_gds != 'Amadeus'
ORDER BY total_annual_value_lift_aed DESC, conversion_propensity_pct DESC
LIMIT 50;

CREATE VIEW vw_retention_watch_accounts AS
SELECT
    agency_id,
    agency_name,
    emirate,
    district,
    monthly_air_segments,
    amadeus_utilization_pct,
    churn_risk_pct,
    total_annual_value_lift_aed,
    recommended_play
FROM scored_uae_agencies
WHERE primary_gds IN ('Amadeus', 'Multi-GDS')
  AND churn_risk_pct >= 55.0
ORDER BY monthly_air_segments DESC, churn_risk_pct DESC;
