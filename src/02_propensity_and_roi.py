import csv
import math
import os
import sqlite3


def sigmoid(z: float) -> float:
    z_clamped = max(-30.0, min(30.0, z))
    return 1.0 / (1.0 + math.exp(-z_clamped))


def score_agencies_and_build_warehouse(
    raw_csv_path: str = "data/raw/uae_2000_travel_agencies.csv",
    sql_schema_path: str = "sql/01_schema_setup.sql",
    db_path: str = "data/processed/vector_pulse.db",
    scored_csv_path: str = "data/processed/scored_uae_agencies.csv",
) -> list[dict]:
    """
    Computes ML logistic conversion propensity, existing account churn risk,
    annual AED value lift (incentives + automation + ADM elimination), assigns
    commercial tiers, and populates both SQLite and Power BI CSV outputs.
    """
    assert os.path.exists(raw_csv_path), f"Missing input dataset: {raw_csv_path}"
    assert os.path.exists(sql_schema_path), f"Missing SQL schema: {sql_schema_path}"

    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    scored_rows = []
    with open(raw_csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            iata = int(row["iata_accredited"])
            consultants = int(row["consultants_count"])
            gds = row["primary_gds"]
            segments = int(row["monthly_air_segments"])
            corp_share = float(row["corporate_share_pct"])
            ndc = int(row["ndc_enabled"])
            auto_reissue = int(row["auto_reissue_adopted"])
            adm_leak = float(row["adm_leakage_aed"])
            maturity = float(row["digital_maturity_score"])
            months_left = int(row["contract_months_remaining"])
            amadeus_util = float(row["amadeus_utilization_pct"])

            # 1. Acquisition Conversion Propensity Model (0-100%)
            if gds == "Amadeus":
                # Upsell propensity for NDC and Amadeus Ticket Changer automation
                z_conv = (
                    -0.45
                    + (0.55 if ndc == 0 else -0.25)
                    + (0.50 if auto_reissue == 0 else -0.20)
                    + (0.015 * maturity)
                    + (0.008 * corp_share)
                    + (0.00018 * min(segments, 9000))
                )
            else:
                # Competitor displacement propensity (Sabre / Travelport / Multi-GDS)
                contract_urgency = 0.85 if months_left <= 6 else (0.25 if months_left <= 12 else -0.45)
                adm_pain = 0.55 if adm_leak >= 4500 else 0.15
                z_conv = (
                    -1.15
                    + contract_urgency
                    + adm_pain
                    + (0.45 * iata)
                    + (0.016 * maturity)
                    + (0.009 * corp_share)
                    + (0.00022 * min(segments, 9000))
                )
            conversion_propensity_pct = round(sigmoid(z_conv) * 100.0, 1)

            # 2. Existing Amadeus Account Retention & Churn Risk Model (0-100%)
            if gds in ("Amadeus", "Multi-GDS"):
                low_util_risk = 1.25 if amadeus_util < 55.0 else (-0.55 if amadeus_util > 80.0 else 0.10)
                no_ndc_risk = 0.45 if ndc == 0 else -0.35
                renewal_risk = 0.55 if months_left <= 5 else -0.20
                z_churn = -0.60 + low_util_risk + no_ndc_risk + renewal_risk - (0.012 * maturity)
                churn_risk_pct = round(sigmoid(z_churn) * 100.0, 1)
            else:
                churn_risk_pct = 0.0

            # 3. Annual Commercial Value Lift in AED (12-month horizon)
            annual_segments = segments * 12
            # Amadeus segment incentive & NDC merchandising rebate (AED 1.85 per eligible segment)
            eligible_share = 0.75 if gds != "Amadeus" else 0.35
            annual_amadeus_incentive_aed = round(annual_segments * eligible_share * 1.85, 2)

            # Consultant productivity + ADM elimination savings (AED)
            reissue_hours_saved = consultants * 14.0 * 12 if auto_reissue == 0 else consultants * 4.0 * 12
            productivity_savings_aed = reissue_hours_saved * 42.0
            adm_recovered_aed = (adm_leak * 12) * (0.78 if auto_reissue == 0 else 0.25)
            annual_automation_savings_aed = round(productivity_savings_aed + adm_recovered_aed, 2)

            total_annual_value_lift_aed = round(
                annual_amadeus_incentive_aed + annual_automation_savings_aed, 2
            )

            # 4. Commercial Segmentation Tier & Next-Best-Action Play
            if gds != "Amadeus" and total_annual_value_lift_aed >= 140000 and conversion_propensity_pct >= 62.0:
                priority_tier = "Platinum Acquisition"
                recommended_play = "Executive GDS Migration + NDC Bonus + Ticket Changer ROI Pitch"
            elif gds != "Amadeus" and conversion_propensity_pct >= 52.0:
                priority_tier = "Gold Acquisition"
                recommended_play = "Consultative Inside Sales Discovery + ADM Elimination Business Case"
            elif gds in ("Amadeus", "Multi-GDS") and churn_risk_pct >= 55.0:
                priority_tier = "Retention Shield"
                recommended_play = "Proactive Account Health Review + NDC Content Enablement Workshop"
            elif gds == "Amadeus" and (ndc == 0 or auto_reissue == 0):
                priority_tier = "Amadeus Expansion"
                recommended_play = "Cross-Sell Amadeus NDC Retailing and Automated Reissue Suite"
            else:
                priority_tier = "Core Growth Nurture"
                recommended_play = "AI-Assisted Quarterly Yield Check-In and Self-Service Webinar"

            enriched = dict(row)
            enriched["iata_accredited"] = iata
            enriched["consultants_count"] = consultants
            enriched["monthly_air_segments"] = segments
            enriched["corporate_share_pct"] = corp_share
            enriched["ndc_enabled"] = ndc
            enriched["auto_reissue_adopted"] = auto_reissue
            enriched["adm_leakage_aed"] = adm_leak
            enriched["digital_maturity_score"] = maturity
            enriched["contract_months_remaining"] = months_left
            enriched["amadeus_utilization_pct"] = amadeus_util
            enriched["conversion_propensity_pct"] = conversion_propensity_pct
            enriched["churn_risk_pct"] = churn_risk_pct
            enriched["annual_amadeus_incentive_aed"] = annual_amadeus_incentive_aed
            enriched["annual_automation_savings_aed"] = annual_automation_savings_aed
            enriched["total_annual_value_lift_aed"] = total_annual_value_lift_aed
            enriched["priority_tier"] = priority_tier
            enriched["recommended_play"] = recommended_play
            scored_rows.append(enriched)

    assert len(scored_rows) == 2000, f"Expected 2000 scored rows, got {len(scored_rows)}"

    # Export Power BI-ready CSV
    with open(scored_csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(scored_rows[0].keys()))
        writer.writeheader()
        writer.writerows(scored_rows)

    # Load into SQLite Relational Warehouse
    with open(sql_schema_path, mode="r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(schema_sql)
        columns = list(scored_rows[0].keys())
        placeholders = ", ".join(["?"] * len(columns))
        insert_sql = f"INSERT INTO scored_uae_agencies ({', '.join(columns)}) VALUES ({placeholders})"
        conn.executemany(insert_sql, [tuple(r[c] for c in columns) for r in scored_rows])
        conn.commit()

        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM scored_uae_agencies")
        db_count = cursor.fetchone()[0]
        assert db_count == 2000, f"SQLite row count mismatch: {db_count}"
    finally:
        conn.close()

    return scored_rows


if __name__ == "__main__":
    rows = score_agencies_and_build_warehouse()
    total_lift = sum(r["total_annual_value_lift_aed"] for r in rows)
    platinum_count = sum(1 for r in rows if r["priority_tier"] == "Platinum Acquisition")
    retention_count = sum(1 for r in rows if r["priority_tier"] == "Retention Shield")

    print("=================================================================")
    print("AMADEUS VECTOR PULSE: PROPENSITY, RETENTION AND SQLITE COMPLETE")
    print("=================================================================")
    print(f"Agencies Scored & Loaded : {len(rows):,}")
    print(f"Total Annual Value Lift  : AED {total_lift:,.2f}")
    print(f"Platinum Acquisition     : {platinum_count:,} high-priority targets")
    print(f"Retention Shield Watch   : {retention_count:,} existing Amadeus accounts")
    print("SQLite Warehouse Saved   : data/processed/vector_pulse.db")
    print("Power BI CSV Saved       : data/processed/scored_uae_agencies.csv")
