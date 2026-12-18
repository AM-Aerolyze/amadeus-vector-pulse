import csv
import os
import random


def generate_uae_agency_market(seed: int = 42, n_agencies: int = 2000) -> list[dict]:
    """
    Deterministically generates 2,000 UAE SME travel agencies using Python's
    signed standard library (100% Windows Application Control safe).
    """
    rng = random.Random(seed)

    emirates = ["Dubai", "Abu Dhabi", "Sharjah", "Northern Emirates"]
    emirate_weights = [0.58, 0.22, 0.12, 0.08]

    zones_by_emirate = {
        "Dubai": ["Deira", "Bur Dubai", "Business Bay", "Sheikh Zayed Road", "JLT and Marina", "Al Barsha"],
        "Abu Dhabi": ["Al Danah", "Khalidiya", "Tourist Club Area", "Mussafah", "Al Ain"],
        "Sharjah": ["Al Majaz", "Rolla", "Al Nahda", "Industrial Area"],
        "Northern Emirates": ["Ras Al Khaimah", "Ajman", "Fujairah", "Umm Al Quwain"],
    }

    gds_providers = ["Amadeus", "Sabre", "Travelport (Galileo)", "Multi-GDS"]
    gds_weights = [0.44, 0.31, 0.17, 0.08]

    segment_focuses = ["Corporate SME", "Leisure and Holidays", "VFR and Ethnic", "MICE and Luxury", "Mixed Portfolio"]
    focus_weights = [0.32, 0.28, 0.20, 0.08, 0.12]

    prefixes = [
        "Al Maha", "Emirates Star", "Desert Pearl", "Golden Falcon", "Arabian Wings",
        "Oasis", "Skyline", "Gulf Horizon", "Royal Palm", "Crescent", "Blue Ocean",
        "Al Noor", "Al Barakah", "Mirage", "Safar", "Silk Route", "Meridian",
        "Prestige", "Crown", "Al Wasl", "Al Ittihad", "Jumeirah", "Zayed", "Qasr",
    ]
    suffixes = [
        "Travel and Tourism", "Holidays LLC", "Corporate Travel", "Aviation Services",
        "World Travel", "Air Links", "Voyages", "Express Travel", "Global Tours",
    ]

    records = []
    for i in range(1, n_agencies + 1):
        emirate = rng.choices(emirates, weights=emirate_weights, k=1)[0]
        district = rng.choice(zones_by_emirate[emirate])
        agency_name = f"{rng.choice(prefixes)} {rng.choice(suffixes)} {i:04d}"

        iata_accredited = 1 if rng.random() < 0.64 else 0
        primary_gds = rng.choices(gds_providers, weights=gds_weights, k=1)[0]
        business_focus = rng.choices(segment_focuses, weights=focus_weights, k=1)[0]

        consultants_count = rng.randint(2, 27)
        base_segments = consultants_count * rng.randint(140, 309)
        iata_mult = 1.35 if iata_accredited == 1 else 0.72
        dubai_mult = 1.18 if emirate == "Dubai" else 1.0
        monthly_air_segments = int(round(base_segments * iata_mult * dubai_mult))

        if business_focus == "Corporate SME":
            corporate_share_pct = round(rng.uniform(65.0, 90.0), 1)
        elif business_focus == "Mixed Portfolio":
            corporate_share_pct = round(rng.uniform(35.0, 60.0), 1)
        else:
            corporate_share_pct = round(rng.uniform(5.0, 30.0), 1)

        ndc_prob = 0.52 if primary_gds == "Amadeus" else 0.18
        ndc_enabled = 1 if rng.random() < ndc_prob else 0

        reissue_prob = 0.46 if primary_gds == "Amadeus" else 0.21
        auto_reissue_adopted = 1 if rng.random() < reissue_prob else 0

        reissue_factor = 0.35 if auto_reissue_adopted == 1 else 1.0
        adm_leakage_aed = round(monthly_air_segments * rng.uniform(0.85, 2.40) * reissue_factor, 2)

        raw_maturity = (
            42
            + (iata_accredited * 14)
            + (ndc_enabled * 16)
            + (auto_reissue_adopted * 12)
            + rng.gauss(0, 10)
        )
        digital_maturity_score = round(max(15.0, min(98.0, raw_maturity)), 1)
        contract_months_remaining = rng.randint(1, 24)

        if primary_gds in ("Amadeus", "Multi-GDS"):
            amadeus_utilization_pct = round(rng.uniform(38.0, 96.0), 1)
        else:
            amadeus_utilization_pct = 0.0

        records.append(
            {
                "agency_id": f"UAE-AGT-{i:04d}",
                "agency_name": agency_name,
                "emirate": emirate,
                "district": district,
                "iata_accredited": iata_accredited,
                "business_focus": business_focus,
                "consultants_count": consultants_count,
                "primary_gds": primary_gds,
                "monthly_air_segments": monthly_air_segments,
                "corporate_share_pct": corporate_share_pct,
                "ndc_enabled": ndc_enabled,
                "auto_reissue_adopted": auto_reissue_adopted,
                "adm_leakage_aed": adm_leakage_aed,
                "digital_maturity_score": digital_maturity_score,
                "contract_months_remaining": contract_months_remaining,
                "amadeus_utilization_pct": amadeus_utilization_pct,
            }
        )

    assert len(records) == n_agencies, f"Expected {n_agencies} rows, got {len(records)}"
    return records


if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)
    market_records = generate_uae_agency_market(seed=42, n_agencies=2000)
    output_path = "data/raw/uae_2000_travel_agencies.csv"

    with open(output_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(market_records[0].keys()))
        writer.writeheader()
        writer.writerows(market_records)

    total_segments = sum(r["monthly_air_segments"] for r in market_records)
    whitespace_count = sum(1 for r in market_records if r["primary_gds"] != "Amadeus")

    print("=================================================================")
    print("AMADEUS VECTOR PULSE: UAE 2,000-AGENCY MARKET GENERATION COMPLETE")
    print("=================================================================")
    print(f"Total Agencies Generated : {len(market_records):,}")
    print(f"Total Monthly Segments   : {total_segments:,}")
    print(f"Non-Amadeus Whitespace   : {whitespace_count:,} agencies")
    print(f"Saved Clean Dataset To   : {output_path}")
