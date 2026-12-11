# NexFreight Logistics — Power BI DAX Measures & What-If Reference Library

**Project:** NexFreight B2B Supply Chain & Unit Economics Audit  
**Author:** Mahammad Ehtaramullah  
**Semantic Model:** `logistics_core` Star Schema (`fact_shipments`, `dim_hubs`, `dim_routes`, `dim_carriers`, `dim_calendar`)  
**Total Measures:** 17 Core & Simulation Measures + 3 What-If Parameter Series  

---

## 1. Core Financial & Unit Economics Measures

These measures establish the top-line to bottom-line P&L conversion across `6,840` B2B linehaul shipments (`₹529.56M` Gross Freight Revenue $\rightarrow$ `₹81.25M` Net Shipment Margin).

### 1.1 `Total Shipments`
```dax
Total Shipments = COUNTROWS('logistics_core fact_shipments')
```
* **Use Case:** Counts total validated B2B dispatches (`6,840` overall) across cargo categories, hubs, and carriers. Used in the Page 1 Segment P&L Matrix and Page 2 Carrier Reliability Scorecard to weigh penalty exposure against shipment volume.

### 1.2 `Total Freight Revenue`
```dax
Total Freight Revenue = SUM('logistics_core fact_shipments'[freight_revenue_inr])
```
* **Use Case:** Calculates gross top-line freight billing (`₹529.56M`). Displayed on Page 1 & Page 2 KPI cards and serves as the denominator for `Net Margin %`.

### 1.3 `Total Linehaul Cost`
```dax
Total Linehaul Cost = SUM('logistics_core fact_shipments'[base_linehaul_cost_inr]) + SUM('logistics_core fact_shipments'[fuel_surcharge_inr])
```
* **Use Case:** Aggregates direct carrier transit and fuel expenses (`₹430.92M`). Acts as the baseline cost pool for the **LTL-to-FTL Consolidation Save %** simulation lever on Page 3.

### 1.4 `Total Detention Penalty`
```dax
Total Detention Penalty = SUM('logistics_core fact_shipments'[detention_penalty_inr])
```
* **Use Case:** Quantifies warehouse demurrage charges incurred when dock turnaround exceeds free gate hours (`₹9.91M` total). Used in the Page 2 dual-axis chart (*Origin Hub Detention Bleed vs. Avg Dock Turnaround*) to isolate `Bhiwandi_WH` (`₹3.90M`) and `Gurugram_WH` (`₹3.60M`).

### 1.5 `Total SLA Rebates`
```dax
Total SLA Rebates = SUM('logistics_core fact_shipments'[sla_rebate_inr])
```
* **Use Case:** Tracks contractual invoice discounts refunded to enterprise clients due to late deliveries (`₹7.47M` total). Powers the Page 2 horizontal bar chart (*Top 8 Highway Corridors by SLA Rebate Leakage*) highlighting `NH44_North_South` (`₹0.79M`) and `NH53_East_Artery` (`₹0.74M`).

### 1.6 `Total Leakage Cost`
```dax
Total Leakage Cost = [Total Detention Penalty] + [Total SLA Rebates]
```
* **Use Case:** Combines avoidable operational penalties into a single headline metric (`₹17.39M`, consuming `17.6%` of pre-leakage operating profit). Displayed as a red alert KPI card on Pages 1 & 2.

### 1.7 `Net Shipment Margin`
```dax
Net Shipment Margin = 
[Total Freight Revenue] 
- [Total Linehaul Cost] 
- [Total Detention Penalty] 
- [Total SLA Rebates]
```
* **Use Case:** Computes true bottom-line profit per shipment (`₹81.25M` baseline). Used across all three pages—including the Page 1 monthly combo chart, category bar chart, and Page 3 baseline comparison cards/charts.

### 1.8 `Net Margin %`
```dax
Net Margin % = DIVIDE([Net Shipment Margin], [Total Freight Revenue], 0)
```
* **Use Case:** Evaluates profitability efficiency (`15.34%` network average), revealing the spread between high-margin `Pharma_ColdChain` (`21.95%`) and margin-compressed `FMCG_Packaged` (`9.49%`).

### 1.9 `Effective Cost per Ton-Km`
```dax
Effective Cost per Ton-Km = 
DIVIDE(
    [Total Linehaul Cost] + [Total Detention Penalty] + [Total SLA Rebates],
    SUM('logistics_core fact_shipments'[ton_km]),
    0
)
```
* **Use Case:** Normalizes total transit + penalty cost by payload weight and distance (`₹4.62 / ton-km` network average). Displayed in the Page 2 Carrier Scorecard to prove that cheap Surface LTL rates (`Gati_KWE` at `₹3.98/ton-km`) carry hidden SLA penalty trade-offs.

---

## 2. SLA Reliability & Operational Bottleneck Measures

These measures power Page 1 (*Macro Command*) and Page 2 (*Hub & SLA Bottlenecks*) to diagnose the `28.52%` network OTIF rate and monsoon service collapse.

### 2.1 `OTIF Shipments`
```dax
OTIF Shipments = 
CALCULATE(
    COUNTROWS('logistics_core fact_shipments'),
    'logistics_core fact_shipments'[is_otif] = 1
)
```
* **Use Case:** Counts shipments delivered both On-Time and In-Full (`1,951` shipments out of `6,840`).

### 2.2 `OTIF Rate %`
```dax
OTIF Rate % = DIVIDE([OTIF Shipments], [Total Shipments], 0)
```
* **Use Case:** Tracks SLA compliance (`28.52%` overall). Used in the Page 1 monthly combo chart (showing the sharp drop from `~39.2%` pre-monsoon to `~18.1%` during July–September) and Page 2 Carrier Scorecard (`BlueDart_B2B` `43.47%` vs. `Gati_KWE` `13.51%`).

### 2.3 `Failed Shipments`
```dax
Failed Shipments = 
CALCULATE(
    COUNTROWS('logistics_core fact_shipments'),
    'logistics_core fact_shipments'[is_otif] = 0
)
```
* **Use Case:** Isolates the `4,889` (`5K`) breached shipments feeding the Page 1 *OTIF Failure Root Causes* donut chart (`68.46%` Carrier Linehaul, `18.86%` Origin Dock, `9.25%` Highway Congestion).

### 2.4 `Avg Dock Turnaround Hrs`
```dax
Avg Dock Turnaround Hrs = AVERAGE('logistics_core fact_shipments'[dock_turnaround_hrs])
```
* **Use Case:** Measures average warehouse loading/unloading dwell time (`4.52 hrs` network average). Plotted as the secondary-axis line on Page 2 to visually correlate `6.28 hrs` at `Bhiwandi_WH` and `6.14 hrs` at `Gurugram_WH` with detention spikes.

---

## 3. Interactive What-If Simulation Parameters & Measures (Page 3)

Built using Power BI **Numeric Range Parameters** (`GENERATESERIES`) so executives can test operational interventions live without altering underlying database records.

### 3.1 What-If Parameter Slicers
* **`Dock Detention Reduction %`:** `GENERATESERIES(0, 0.80, 0.05)` — Default benchmark: **`40%` (`0.40`)** (Gate slot scheduling at Bhiwandi & Gurugram).
* **`Monsoon SLA Rebate Cut %`:** `GENERATESERIES(0, 0.80, 0.05)` — Default benchmark: **`45%` (`0.45`)** (Monsoon relay FTL routing on NH44/NH53).
* **`LTL Consolidation Save %`:** `GENERATESERIES(0, 0.10, 0.005)` — Default benchmark: **`2%` (`0.02`)** (Consolidating sub-75% Surface LTL loads into Part-Truckload).

### 3.2 `Simulated Detention Savings`
```dax
Simulated Detention Savings = 
[Total Detention Penalty] * 'Dock Detention Reduction %'[Dock Detention Reduction % Value]
```
* **Use Case:** Calculates direct demurrage savings (`₹3.97M` at `40%` reduction, representing `24.87%` of total projected lift).

### 3.3 `Simulated SLA Rebate Savings`
```dax
Simulated SLA Rebate Savings = 
[Total SLA Rebates] * 'Monsoon SLA Rebate Cut %'[Monsoon SLA Rebate Cut % Value]
```
* **Use Case:** Models contractual penalty avoidance from monsoon relay buffers (`₹3.36M` at `45%` reduction, representing `21.09%` of total lift).

### 3.4 `Simulated Consolidation Savings`
```dax
Simulated Consolidation Savings = 
[Total Linehaul Cost] * 'LTL Consolidation Save %'[LTL Consolidation Save % Value]
```
* **Use Case:** Quantifies linehaul rate efficiency from pooling fragmented LTL shipments (`₹8.62M` at `2%` save, representing `54.04%` of total lift).

### 3.5 `Total Simulated Margin Lift`
```dax
Total Simulated Margin Lift = 
[Simulated Detention Savings] 
+ [Simulated SLA Rebate Savings] 
+ [Simulated Consolidation Savings]
```
* **Use Case:** Sums all three operational recovery levers into incremental bottom-line profit (`+₹15.95M` at benchmark slider settings).

### 3.6 `Projected Net Margin` & `Projected Net Margin %`
```dax
Projected Net Margin = [Net Shipment Margin] + [Total Simulated Margin Lift]

Projected Net Margin % = DIVIDE([Projected Net Margin], [Total Freight Revenue], 0)
```
* **Use Case:** Displays post-intervention profitability (`₹97.20M` and `18.35%`, a **`+301 bps`** expansion over the `15.34%` baseline) across Page 3 KPI cards, the Origin Hub comparison column chart, and the *Margin % Lift by Category* matrix (`FMCG_Packaged` lifting from `9.49%` to `12.69%`).