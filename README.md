# ETIHAD AIRWAYS | AMADEUS UAE COMMERCIAL TERRITORY & REVENUE INTELLIGENCE (`amadeus-vector-pulse`)

**An end-to-end Commercial Business Intelligence, Propensity Scoring & Revenue Lift Decision Suite covering 2,000 UAE travel agencies across all seven Emirates.**

**[ Launch Live Interactive Web Dashboard](https://am-aerolyze.github.io/amadeus-vector-pulse/)** &nbsp;|&nbsp; **[ Power BI Executive Command Center](powerbi/)** &nbsp;|&nbsp; **[ Excel Agency ROI Simulator](excel/Amadeus_Agency_ROI_Simulator-v2.xlsx)**

---

## Executive Overview

Built to mirror commercial territory management across the **Etihad Airways × Amadeus UAE** joint distribution ecosystem, this platform transforms UAE travel agency market data into a prioritized acquisition and retention engine:

* **Total Addressable Market (TAM):** **2,000 UAE travel agencies** generating **8,159,555 monthly air segments** (**97.91M annualized segments**).
* **Competitive GDS Whitespace (SAM):** **1,136 non-Amadeus agencies (56.8%)** currently anchored on Sabre (**31.2%**), Travelport Galileo (**17.4%**), and Multi-GDS setups (**8.2%**) alongside **864 installed-base Amadeus agencies (43.2%)**.
* **Tier-1 Conquest Pipeline:** **645 Platinum Acquisition targets** identified via deterministic conversion propensity scoring (`≥75%` score), unlocking **AED 356.68 million** in combined annual segment incentives, NDC retailing lift, and automated ADM/reissue savings.

---

## Power BI Command Center

![Etihad Airways Amadeus UAE Territory Command Dashboard](powerbi/UAE_Territory_Command_Dashboard.png)

* **Interactive Territory Slicers:** Instant filtering by **Emirate** (`Dubai`, `Abu Dhabi`, `Sharjah`, `Northern Emirates`) and **Incumbent GDS** (`Amadeus`, `Sabre`, `Travelport`, `Multi-GDS`).
* **Visual Decision Architecture:**
  1. **Territory Opportunity (`Stacked Bar`):** Quantifies AED revenue lift by Emirate and incumbent GDS displacement pool (`Dubai: AED 224.81M`, `Abu Dhabi: AED 71.49M`, `Sharjah: AED 37.22M`, `Northern Emirates: AED 23.17M`).
  2. **Prioritization Matrix (`Scatter Bubble`):** Maps conversion propensity against monthly segment volume, sized by annual automation savings and segmented by commercial tier.
  3. **Segment Mix (`Clustered Column`):** Evaluates value concentration across `Corporate SME`, `Leisure & Holidays`, `VFR & Ethnic`, `Mixed Portfolio`, and `MICE & Luxury`.
  4. **Actionable Execution Table:** Ranks priority accounts with inline propensity data bars and tailored commercial sales plays.

---

## Interactive SME Agency ROI Simulator (`excel/`)

The companion workbook ([`excel/Amadeus_Agency_ROI_Simulator-v2.xlsx`](excel/Amadeus_Agency_ROI_Simulator-v2.xlsx)) models unit-level agency economics across three reconciled tabs (`Agency_ROI_Calculator`, `UAE_2000_Market_Rollup`, and `Competitor_GDS_Matrix`):

* **Benchmark Agency Profile:** 12 ticketing consultants | 3,200 monthly air segments | 80% Amadeus share migration | AED 5,400/mo manual ADM exposure.
* **Year-1 Value Breakdown:** **AED 56,832** segment & NDC incentives + **AED 84,672** reissue productivity recovery + **AED 50,544** automated ADM prevention − **AED 18,000** one-time onboarding = **AED 174,048 Net Year-1 Value Lift** (**966.9% Year-1 Net ROI**; **AED 589,654** 3-year cumulative value).

---

## Repository Architecture

```text
amadeus-vector-pulse/
├── index.html                                         # Live interactive web dashboard (GitHub Pages)
├── README.md                                          # Project documentation & executive showcase
├── requirements.txt                                   # Python runtime dependencies
├── .gitignore                                         # Repository hygiene rules
├── data/
│   ├── raw/uae_2000_travel_agencies.csv               # Synthetic 2,000-agency UAE TAM dataset
│   └── processed/                                     # Scored agency tables, SQLite DB & JSON prompts
├── src/
│   ├── 01_generate_uae_market.py                      # Realistic UAE territory & GDS distribution generator
│   ├── 02_propensity_and_roi.py                       # Conversion propensity scoring & unit-economics engine
│   └── 03_genai_sales_copilot.py                      # Automated account-brief generator for top 50 targets
├── sql/
│   ├── 01_schema_setup.sql                            # Relational SQLite warehouse schema
│   └── 02_kpi_queries.sql                             # Executive territory rollup & displacement queries
├── powerbi/
│   ├── Etihad_Amadeus_UAE_Territory_Intelligence.pbix # Full Power BI Desktop report
│   └── UAE_Territory_Command_Dashboard.png            # High-resolution executive dashboard export
├── excel/
│   └── Amadeus_Agency_ROI_Simulator-v2.xlsx           # 3-tab dynamic financial ROI & territory model
└── docs/
    ├── Executive_Commercial_Intelligence_Briefing.md  # Board-level territory & GTM strategy report
    └── Top_50_UAE_Agency_AI_Sales_Briefs.md           # Account-specific commercial pitch briefs
```

---

## Quick Start & Local Execution

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run end-to-end scoring & AI sales brief pipeline
python src/01_generate_uae_market.py
python src/02_propensity_and_roi.py
python src/03_genai_sales_copilot.py
```

---

## Disclaimer

*This repository is an independent commercial analytics and business intelligence portfolio project created solely for demonstration, technical evaluation, and educational purposes. All agency records, segment volumes, GDS market shares, propensity scores, and financial projections are synthetically modeled based on publicly available UAE aviation and travel distribution industry benchmarks. This project is not affiliated with, endorsed by, or representative of proprietary internal data from Etihad Airways or Amadeus IT Group.*

**Author:** Muhammad Ashger | Abu Dhabi, UAE
