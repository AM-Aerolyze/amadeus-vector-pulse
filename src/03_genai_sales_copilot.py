import json
import os
import sqlite3


def generate_ai_sales_copilot_assets(
    db_path: str = "data/processed/vector_pulse.db",
    prompts_json_path: str = "data/processed/ai_copilot_prompts.json",
    playbook_md_path: str = "docs/Top_50_UAE_Agency_AI_Sales_Briefs.md",
) -> int:
    """
    Queries the Top 50 Platinum UAE SME travel agency acquisition targets from SQLite,
    builds structured Generative AI prompt payloads (for ChatGPT, Claude, and Copilot),
    and generates a ready-to-execute B2B sales brief and objection-handling playbook.
    """
    assert os.path.exists(db_path), f"Missing SQLite database: {db_path}"
    os.makedirs(os.path.dirname(prompts_json_path), exist_ok=True)
    os.makedirs(os.path.dirname(playbook_md_path), exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                agency_id,
                agency_name,
                emirate,
                district,
                iata_accredited,
                business_focus,
                consultants_count,
                primary_gds,
                monthly_air_segments,
                corporate_share_pct,
                adm_leakage_aed,
                contract_months_remaining,
                conversion_propensity_pct,
                annual_amadeus_incentive_aed,
                annual_automation_savings_aed,
                total_annual_value_lift_aed,
                recommended_play
            FROM scored_uae_agencies
            WHERE primary_gds != 'Amadeus'
            ORDER BY total_annual_value_lift_aed DESC, conversion_propensity_pct DESC
            LIMIT 50;
            """
        )
        top_50 = [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

    assert len(top_50) == 50, f"Expected 50 top targets, retrieved {len(top_50)}"

    copilot_prompts = []
    md_lines = [
        "# Amadeus Vector Pulse: Top 50 UAE SME Travel Agency AI Sales Briefs",
        "",
        "**Prepared By:** Muhammad Asgher | Sales Representative - Amadeus Candidate (Dubai, UAE)",
        "**Data Source:** `data/processed/vector_pulse.db` (Top 50 Platinum Acquisition Targets)",
        "**AI Workflow:** Structured for ChatGPT, Claude, and Microsoft Copilot inside sales execution.",
        "",
        "---",
        "",
    ]

    for rank, ag in enumerate(top_50, start=1):
        competitor = ag["primary_gds"]
        if "Sabre" in competitor:
            objection_hook = (
                "Counter Sabre switching friction with Amadeus zero-downtime parallel cutover, "
                "automated Ticket Changer reissues, and full Etihad and regional NDC content parity."
            )
        elif "Travelport" in competitor:
            objection_hook = (
                "Address Galileo manual reissue bottlenecks and ADM leakage by demonstrating "
                "Amadeus automated fare auditing and single-screen NDC plus EDIFACT retailing."
            )
        else:
            objection_hook = (
                "Consolidate fragmented Multi-GDS volume onto Amadeus to unlock higher tier "
                "segment incentives and eliminate split-PNR servicing overhead."
            )

        system_prompt = (
            "You are a Senior Amadeus Commercial Representative in Dubai. Write a concise, "
            "consultative B2B outreach email to a UAE SME travel agency Managing Director "
            "focusing on booking productivity, ADM reduction, and segment incentive growth."
        )
        user_prompt = (
            f"Agency: {ag['agency_name']} ({ag['district']}, {ag['emirate']}) | "
            f"Current GDS: {competitor} | Focus: {ag['business_focus']} ({ag['corporate_share_pct']}% corporate) | "
            f"Consultants: {ag['consultants_count']} | Monthly Segments: {ag['monthly_air_segments']:,} | "
            f"Contract Renewal Window: {ag['contract_months_remaining']} months | "
            f"Projected Annual Amadeus Value Lift: AED {ag['total_annual_value_lift_aed']:,.2f} "
            f"(AED {ag['annual_amadeus_incentive_aed']:,.2f} incentives + "
            f"AED {ag['annual_automation_savings_aed']:,.2f} automation and ADM savings). "
            f"Primary Value Hook: {objection_hook}"
        )

        copilot_prompts.append(
            {
                "rank": rank,
                "agency_id": ag["agency_id"],
                "agency_name": ag["agency_name"],
                "emirate": ag["emirate"],
                "primary_gds": competitor,
                "conversion_propensity_pct": ag["conversion_propensity_pct"],
                "total_annual_value_lift_aed": ag["total_annual_value_lift_aed"],
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
            }
        )

        md_lines.extend(
            [
                f"## Rank #{rank:02d}: {ag['agency_name']} (`{ag['agency_id']}`)",
                f"- **Location and Segment:** {ag['district']}, {ag['emirate']} | {ag['business_focus']} ({ag['corporate_share_pct']}% Corporate)",
                f"- **Current GDS and Renewal Window:** {competitor} | {ag['contract_months_remaining']} Months Remaining",
                f"- **Volume and Propensity:** {ag['monthly_air_segments']:,} monthly segments ({ag['consultants_count']} consultants) | **{ag['conversion_propensity_pct']}% Conversion Propensity**",
                f"- **Projected 12-Month Amadeus Value Lift:** **AED {ag['total_annual_value_lift_aed']:,.2f}** (Incentives: AED {ag['annual_amadeus_incentive_aed']:,.2f} | Automation and ADM Savings: AED {ag['annual_automation_savings_aed']:,.2f})",
                f"- **Consultative Strategy:** {objection_hook}",
                "",
                "### Ready-to-Send Inside Sales Outreach Draft",
                f"> **Subject:** Unlocking AED {ag['total_annual_value_lift_aed']:,.0f} in Annual Ticketing Efficiency and Segment Incentives for {ag['agency_name']}",
                ">",
                f"> Dear Managing Director,",
                ">",
                f"> Reviewing travel agency performance benchmarks across {ag['district']} and {ag['emirate']}, agencies with {ag['consultants_count']} consultants handling {ag['monthly_air_segments']:,} monthly air segments typically lose significant margin to manual ticket reissues and fragmented NDC workflows.",
                ">",
                f"> Ahead of your upcoming {competitor} contract renewal window ({ag['contract_months_remaining']} months), I would welcome a brief 15-minute consultation to share a tailored business case showing how transitioning to **Amadeus** can deliver approximately **AED {ag['annual_automation_savings_aed']:,.0f}** in consultant productivity and ADM prevention alongside **AED {ag['annual_amadeus_incentive_aed']:,.0f}** in annual segment incentives.",
                ">",
                "> Best regards,",
                "> **Muhammad Asgher** | Commercial Aviation and Amadeus Travel Technology Specialist (Dubai, UAE)",
                "",
                "---",
                "",
            ]
        )

    with open(prompts_json_path, mode="w", encoding="utf-8") as f:
        json.dump(copilot_prompts, f, indent=2)

    with open(playbook_md_path, mode="w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    return len(top_50)


if __name__ == "__main__":
    count = generate_ai_sales_copilot_assets()
    print("=================================================================")
    print("AMADEUS VECTOR PULSE: GENERATIVE AI SALES COPILOT COMPLETE")
    print("=================================================================")
    print(f"Platinum Briefs Built    : {count} customized UAE agency proposals")
    print("LLM JSON Payloads Saved  : data/processed/ai_copilot_prompts.json")
    print("Sales Playbook Saved     : docs/Top_50_UAE_Agency_AI_Sales_Briefs.md")
