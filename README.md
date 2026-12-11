# NexFreight Logistics: B2B Supply Chain & Unit Economics Analytics

An end-to-end B2B logistics analytics engineering and unit-economics diagnostic project evaluating net margin compression, origin hub dock turnaround bottlenecks, monsoon SLA degradation, carrier reliability trade-offs, and margin recovery across 6,840 linehaul shipments.

[![Executive Deck](https://img.shields.io/badge/Executive_Deck-PDF_Download-1F4E78?style=for-the-badge&logo=adobeacrobatreader)](docs/NexFreight%20Logistics%20Executive%20Case%20Study.pdf)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791?style=for-the-badge&logo=postgresql)](sql/)
[![Power BI](https://img.shields.io/badge/Dashboard-Power_BI-F2C811?style=for-the-badge&logo=powerbi)](powerbi/)
[![Python](https://img.shields.io/badge/Stack-Python_3.13-3776AB?style=for-the-badge&logo=python)](scripts/)

---

## Executive Presentation Deck

An 18-slide executive case study covering business context, PostgreSQL star-schema governance, SciPy hypothesis proofs, full-bleed Power BI dashboard views, and commercial margin recovery recommendations is available in the repository:

👉 [**View Executive Presentation (PDF)**](docs/NexFreight%20Logistics%20Executive%20Case%20Study.pdf)  
📊 [**View Exported 3-Page Power BI Dashboard (PDF)**](powerbi/NexFreight_Executive_Dashboard.pdf)  
📐 [**View Power BI DAX & Simulator Reference (MD)**](powerbi/NexFreight_dax_reference.md)

---

## 1. Project Architecture & Pipeline Flow

The project follows a multi-tier analytics engineering pipeline from raw EDI shipment log generation to interactive What-If margin simulation:

```text
[scripts/01_generate_dataset.py]
         │ (6,880 raw EDI logs → 6,840 deduplicated shipments | 6 hubs | 5 carriers)
         ▼
[scripts/03_build_excel_model.py → excel_analysis/freight_cost_audit.xlsx]
         │ (Spreadsheet audit model: Freight Revenue, Detention Bleed, SLA Rebates & Scenarios)
         ▼
[notebooks/01_eda_and_stats.ipynb]
         │ (Pandas / NumPy / SciPy: Mann-Whitney U, Welch two-sample t-test & Chi-Square proofs)
         ▼
[sql/01_schema_ddl.sql & scripts/02_etl_load_postgres.py]
         │ (Psycopg2 ingestion into 3NF star schema under logistics_core)
         ▼
[sql/02_business_queries.sql]
         │ (CTEs & window queries: hub turnaround bleed, corridor SLA leakage & INR/ton-km audit)
         ▼
[Power BI Desktop]
           (3-page executive suite, 17 DAX measures, 3 What-If Numeric Range sliders)
```

---

## 2. Core Technical Stack

| Domain | Technology / Library | Application in NexFreight Logistics |
| :--- | :--- | :--- |
| **Synthetic Modeling & ETL** | Python 3.13, Pandas, NumPy | EDI generation & deduplication (`6,880 → 6,840` rows), median dock hour imputation, and `INR/ton-km` derivation |
| **Spreadsheet Audit Model** | Microsoft Excel (`openpyxl`) | Automated `SUMIFS` unit-economics reconciliation & 3-scenario workbook (`excel_analysis/freight_cost_audit.xlsx`) |
| **Inferential Statistics** | SciPy (`scipy.stats`), Jupyter | Mann-Whitney U hub test, Welch two-sample monsoon t-test (-21.1 pp OTIF), and Chi-Square LTL independence test |
| **Data Warehousing** | PostgreSQL, Psycopg2 | 3NF relational star schema (`logistics_core`), foreign key constraints, and CTE/window audit queries |
| **Business Intelligence** | Power BI Desktop, DAX | 3-page executive suite (16:9), synced global slicers, 17 DAX measures, and 3-lever What-If margin simulator |

---

## 3. Business Case Study: NexFreight Logistics Unit Economics & SLA Diagnostic

### Executive Summary & Market Context
NexFreight Logistics operates a pan-India B2B linehaul freight network transporting cargo across **Express FTL, Relay FTL, Part Truckload (PTL), and Surface LTL** modes for **5 enterprise cargo categories** (`Pharma_ColdChain`, `Electronics_HighValue`, `Industrial_Auto`, `Apparel_Retail`, and `FMCG_Packaged`) across **6 origin warehouse hubs**, **16 highway corridors**, and **5 carrier partners** (`BlueDart_B2B`, `Rivigo_Linehaul`, `Delhivery_Freight`, `Safexpress_Cargo`, and `Gati_KWE`). Over a six-month operating window (April–September 2026), the network generated **₹529.56M** in gross freight revenue across **6,840 validated shipments**.

Despite strong top-line revenue scale, shipment-level unit economics audits revealed severe margin erosion between gross freight billing and net retained profit. This diagnostic case study was designed to trace rupee-level unit economics across cargo categories, isolate warehouse turnaround bottlenecks and monsoon corridor delays driving SLA breaches, evaluate carrier reliability vs. unit cost trade-offs, and build a live What-If simulator for operational margin recovery.

---

### The Core Problem Statement: Top-Line Freight Revenue Masking Penalty Bleed
B2B linehaul profitability depends on controlling linehaul transit expenses while minimizing contractual demurrage and late-delivery penalties. Bottom-line margin was eroded by three operational leakages:

1. **Origin Warehouse Turnaround & Detention Bleed:** Slow dock loading and gate congestion at **Bhiwandi_WH (`6.28 hrs` avg turnaround, `₹3.90M` bleed)** and **Gurugram_WH (`6.14 hrs` avg turnaround, `₹3.60M` bleed)** generated **75.6% (`₹7.50M`)** of the network's **₹9.91M** total detention penalty cost.
2. **Monsoon Transit Collapse & Highway Corridor Rebates (Jul–Sep):** Network On-Time In-Full (**OTIF**) compliance dropped by **-21.1 percentage points** from **39.2% pre-monsoon (Apr–Jun)** to **18.1% during monsoon (Jul–Sep)**, driving **₹7.47M** in contractual SLA rebates concentrated along **NH44 North-South (`₹0.79M`)**, **NH53 East Artery (`₹0.74M`)**, and **NH16 Coastal Trunk (`₹0.69M`)**.
3. **Surface LTL Reliability Trade-Off:** While `Gati_KWE` (`₹3.98/ton-km`) and `Safexpress_Cargo` (`₹4.12/ton-km`) offered lower nominal linehaul rates, their **Surface LTL** service suffered **13.51%** and **21.40% OTIF** (`3.2x` breach odds vs. FTL), compressing high-volume **FMCG_Packaged** net margin to just **9.49%**.

---

### Granular Unit Economics Waterfall
To audit every rupee from gross freight billing to net shipment profit, a full P&L conversion bridge was modeled across all 6,840 validated shipments:

| Unit Economics Component | Absolute Value (INR) | Share of Revenue | Operational Driver |
| :--- | :--- | :--- | :--- |
| **Gross Freight Revenue** | **₹529.56M** | **100.00%** | 6,840 B2B linehaul shipments across 5 cargo categories |
| *(-) Direct Carrier & Fuel Cost* | -₹430.92M | -81.37% | Base carrier linehaul + fuel surcharge (`₹4.62` effective cost/ton-km) |
| *(-) Origin Hub Detention Penalty* | -₹9.91M | -1.87% | `75.6%` concentrated at Bhiwandi & Gurugram hubs |
| *(-) Late Delivery SLA Rebates* | -₹7.47M | -1.41% | Triggered by monsoon corridor delays & Surface LTL transit misses |
| **(=) Net Shipment Margin** | **₹81.25M** | **15.34%** | **True retained net shipment profit across the network** |

> **Key Realization:** Combined operational penalties of **₹17.39M** (`₹9.91M` detention + `₹7.47M` SLA rebates) consumed **17.6% of pre-leakage operating profit**, pulling network OTIF down to **28.52%** (`4,889` breached shipments).

---

### Statistical Validation & Hypothesis Testing
To confirm that hub dock congestion, monsoon transit delays, and Surface LTL failures were systemic rather than random noise, three formal hypothesis tests were executed in Python ([`notebooks/01_eda_and_stats.ipynb`](notebooks/01_eda_and_stats.ipynb)):

* **Hypothesis 1 (Origin Hub Turnaround Disparity):** A non-parametric Mann-Whitney U test compared dock turnaround hours between congested hubs (`Bhiwandi_WH`, `Gurugram_WH`) and the remaining 4 regional hubs:
  * **Result:** Median turnaround of **6.21 hrs** vs. **3.56 hrs**, $p\text{-value} < 0.0001$.
  * **Inference:** Confirmed statistically significant dock bottlenecks driving the `₹7.50M` detention concentration.
* **Hypothesis 2 (Monsoon Seasonal OTIF & Margin Shock):** A Welch two-sample independent $t$-test compared shipment delivery performance between Pre-Monsoon (`Apr–Jun`) and Monsoon (`Jul–Sep`) periods assuming unequal variances:
  * **Result:** OTIF dropped from **39.2% to 18.1% (-21.1 pp)** and monthly margin fell from `~₹14.8M/mo` to `~₹12.1M/mo`, $p\text{-value} < 0.0001$.
  * **Inference:** Validated the need for seasonal relay routing buffers on trunk corridors during Q2–Q3 monsoon months.
* **Hypothesis 3 (Surface LTL Mode vs. SLA Breach Independence):** A Chi-Square ($\chi^2$) test of independence evaluated SLA compliance across service modes (`Surface_LTL` vs. `Express_FTL` / `Relay_FTL`):
  * **Result:** $p\text{-value} < 0.0001$, with Surface LTL exhibiting **3.2x higher SLA breach odds** (`13.51%–21.40%` OTIF vs. `36.30%–43.47%` on FTL).

---

### Tactical Findings & Root-Cause Diagnosis
1. **Carrier Reliability vs. Unit Cost Gap:** `BlueDart_B2B` (`43.47%` OTIF, `₹5.49/ton-km`) and `Rivigo_Linehaul` (`36.30%` OTIF, `₹5.02/ton-km`) maintained strong SLA compliance for high-value pharma and electronics, whereas `Gati_KWE` (`13.51%` OTIF) drove severe SLA penalty bleed despite its low `₹3.98/ton-km` base rate.
2. **Primary OTIF Failure Root Causes:** Across all 4,889 failed shipments, **Carrier Linehaul Delays** accounted for **68.46%** of breaches, followed by **Origin Dock Delays (18.86%)** and **Highway Congestion (9.25%)**.
3. **Cargo Segment Margin Divergence:** `Pharma_ColdChain` (**21.95%** net margin) and `Electronics_HighValue` (**19.70%** net margin) anchored network profitability, whereas `FMCG_Packaged` (**9.49%** net margin on `₹143.33M` revenue) suffered the highest absolute leakage (`₹5.10M` combined detention + rebates).

---

### Strategic Policy Recommendations
Based on the interactive What-If simulator built in Power BI, three operational interventions were proposed:

1. **Gate Slot Scheduling at Bhiwandi & Gurugram (`40%` Detention Cut → `+₹3.97M`):** Deploy pre-booked dock arrival windows and dedicated loading bays at `Bhiwandi_WH` and `Gurugram_WH` to cut turnaround from `6.2+ hrs` toward `<4.0 hrs` (`24.87%` of total recovery).
2. **Monsoon Relay FTL Routing on Trunk Corridors (`45%` SLA Rebate Cut → `+₹3.36M`):** Shift July–September `NH44_North_South` and `NH53_East_Artery` shipments onto driver-swap `Relay_FTL` pools to prevent monsoon transit delays (`21.09%` of total recovery).
3. **LTL-to-PTL/FTL Load Consolidation (`2%` Linehaul Save → `+₹8.62M`):** Pool sub-75% load-factor `Surface_LTL` orders onto `Part_Truckload` trunks, lifting `FMCG_Packaged` net margin from **9.49% to 12.69%** (`54.04%` of total recovery).
4. **Simulated P&L Recovery:** Combining all three levers expands Net Shipment Margin by **+₹15.95M (+301 bps lift)**—lifting total net margin from **₹81.25M (`15.34%`)** to **₹97.20M (`18.35%`)** without adding fleet capital expenditure.

---

## 4. Power BI Analytics Suite

> **Note on Workbook Availability:** To protect project design IP, the raw `.pbix` binary is excluded from public repository downloads. All visual architecture, star-schema relationships, and calculated DAX measures are documented below and in [`powerbi/NexFreight_dax_reference.md`](powerbi/NexFreight_dax_reference.md). Live walkthroughs of the `.pbix` workbook and interactive scenario demonstrations are presented locally during technical interview discussions.

### Page 1: Executive Macro Command
Executive command view tracking top-line revenue-to-margin conversion (`₹529.56M → ₹81.25M`), monthly monsoon OTIF compression, OTIF failure root-cause breakdown (`68.46%` carrier linehaul), and a cargo segment unit economics & leakage matrix.

![Page 1: Executive Macro Command](powerbi/assets/page1_macro_command.png)

---

### Page 2: Hub & SLA Bottlenecks
Diagnostic root-cause view plotting origin hub detention bleed against average dock turnaround hours (`6.28 hrs` at Bhiwandi, `6.14 hrs` at Gurugram), ranking the top 8 highway corridors by SLA rebate leakage, and comparing carrier OTIF rates against effective `INR/ton-km` unit cost.

![Page 2: Hub & SLA Bottlenecks](powerbi/assets/page2_bottlenecks.png)

---

### Page 3: Interactive What-If Margin Recovery Simulator
Dynamic decision engine using three DAX Numeric Range sliders (`Dock Slot Detention Reduction %`, `Monsoon & Relay SLA Rebate Cut %`, and `LTL-to-FTL Consolidation Save %`) to model live net margin expansion (`+₹15.95M` / `18.35%`) across origin hubs and cargo segments.

![Page 3: What-If Margin Simulator](powerbi/assets/page3_simulator.png)

---

## 5. Database Schema (PostgreSQL 3NF Star Schema)

The analytical warehouse is structured into a 3NF star schema under the `logistics_core` schema:

* **`logistics_core.fact_shipments`** (6,840 rows): Granular shipment records capturing gross freight revenue, base linehaul cost, fuel surcharge, detention penalties, SLA rebates, dock turnaround hours, ton-km, and OTIF compliance flags.
* **`logistics_core.dim_hubs`** (6 rows): Origin and destination warehouse hub profiles, regional zones, and dock bay capacities.
* **`logistics_core.dim_routes`** (16 rows): Highway corridor definitions (`NH44`, `NH53`, `NH16`, `NH19`), transit distances (`km`), and target SLA windows.
* **`logistics_core.dim_carriers`** (5 rows): Carrier partner profiles (`BlueDart_B2B`, `Rivigo_Linehaul`, `Delhivery_Freight`, `Safexpress_Cargo`, `Gati_KWE`) and freight service modes (`Express_FTL`, `Relay_FTL`, `Part_Truckload`, `Surface_LTL`).
* **`logistics_core.dim_calendar`** (183 rows): Daily calendar lookup covering April–September 2026 with `is_monsoon_season` flags for seasonal slicing.

Refer to [`sql/01_schema_ddl.sql`](sql/01_schema_ddl.sql) and [`sql/02_business_queries.sql`](sql/02_business_queries.sql) for table definitions, constraints, and diagnostic audit queries.

---

## 6. Repository Structure

```text
NexFreight_Logistics_Analytics/
├── data/
│   ├── dim_carriers.csv
│   ├── dim_hubs.csv
│   ├── dim_routes.csv
│   ├── nexfreight_cleaned_shipments.csv
│   └── nexfreight_raw_shipments.csv
├── docs/
│   └── NexFreight Logistics Executive Case Study.pdf
├── excel_analysis/
│   └── freight_cost_audit.xlsx
├── notebooks/
│   ├── charts/
│   │   ├── 01_hub_and_corridor_leakage.png
│   │   └── 02_monsoon_and_breach_attribution.png
│   └── 01_eda_and_stats.ipynb
├── powerbi/
│   ├── assets/
│   │   ├── page1_macro_command.png
│   │   ├── page2_bottlenecks.png
│   │   └── page3_simulator.png
│   ├── NexFreight_dax_reference.md
│   └── NexFreight_Executive_Dashboard.pdf
├── scripts/
│   ├── 01_generate_dataset.py
│   ├── 02_etl_load_postgres.py
│   └── 03_build_excel_model.py
├── sql/
│   ├── 01_schema_ddl.sql
│   └── 02_business_queries.sql
├── .gitignore
├── README.md
└── requirements.txt
```

---

## 7. How to Run Locally

### Prerequisites
* Python 3.10+ (tested on Python 3.13)
* PostgreSQL (v14 or higher recommended)

### Installation & Execution
1. Clone the repository:
   ```bash
   git clone https://github.com/Ehtaram/NexFreight_Logistics_Analytics.git
   cd NexFreight_Logistics_Analytics
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Pipeline execution sequence:
   ```bash
   # Step 1: Generate & clean EDI shipment logs and dimension tables
   python scripts/01_generate_dataset.py

   # Step 2: Build the Excel unit-economics & scenario audit workbook
   python scripts/03_build_excel_model.py

   # Step 3: Run EDA & SciPy statistical hypothesis tests
   jupyter notebook notebooks/01_eda_and_stats.ipynb

   # Step 4: Create PostgreSQL logistics_core star-schema tables
   psql -U postgres -d nexfreight_db -f sql/01_schema_ddl.sql

   # Step 5: Load cleaned data into PostgreSQL
   python scripts/02_etl_load_postgres.py

   # Step 6: Execute SQL unit-economics & SLA bottleneck queries
   psql -U postgres -d nexfreight_db -f sql/02_business_queries.sql
   ```

---

**Developed by:** Mahammad Ehtaramullah | [GitHub Portfolio](https://github.com/Ehtaram)