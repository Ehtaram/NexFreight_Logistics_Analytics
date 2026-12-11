import os
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

os.makedirs("excel_analysis", exist_ok=True)
df = pd.read_csv("data/nexfreight_cleaned_shipments.csv")
hubs = pd.read_csv("data/dim_hubs.csv")
routes = pd.read_csv("data/dim_routes.csv")

wb = openpyxl.Workbook()

# Styling palette
NAVY_FILL = PatternFill("solid", fgColor="1B365D")
SUBHEADER_FILL = PatternFill("solid", fgColor="D9E1F2")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
ACCENT_FILL = PatternFill("solid", fgColor="E2EFDA")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
BOLD_FONT = Font(name="Calibri", size=11, bold=True, color="000000")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1B365D")
THIN_BORDER = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)

# TAB 4: Clean_Shipments_Data (Source Table for Formulas)
ws_data = wb.active
ws_data.title = "Clean_Shipments_Data"

cols = list(df.columns)
for c_idx, col_name in enumerate(cols, start=1):
    cell = ws_data.cell(row=1, column=c_idx, value=col_name)
    cell.font = HEADER_FONT
    cell.fill = NAVY_FILL
    cell.alignment = Alignment(horizontal="center")

for r_idx, row in enumerate(df.itertuples(index=False), start=2):
    for c_idx, val in enumerate(row, start=1):
        ws_data.cell(row=r_idx, column=c_idx, value=val)

n_rows = len(df) + 1
col_map = {name: get_column_letter(idx) for idx, name in enumerate(cols, start=1)}

# TAB 1: Executive_Summary & What-If Simulator
ws_exec = wb.create_sheet("Executive_Summary", 0)
ws_exec["B2"] = "NexFreight B2B Logistics — Unit Economics & Margin Recovery Simulator"
ws_exec["B2"].font = TITLE_FONT

# Baseline KPIs (Formula-driven from Clean_Shipments_Data)
kpis = [
    ("Total Shipments", f"=COUNTA(Clean_Shipments_Data!${col_map['shipment_id']}$2:${col_map['shipment_id']}${n_rows})", "#,##0"),
    ("Total Freight Revenue (INR)", f"=SUM(Clean_Shipments_Data!${col_map['client_freight_rev_inr']}$2:${col_map['client_freight_rev_inr']}${n_rows})", "₹#,##0"),
    ("Base Carrier Cost (INR)", f"=SUM(Clean_Shipments_Data!${col_map['base_carrier_cost_inr']}$2:${col_map['base_carrier_cost_inr']}${n_rows})", "₹#,##0"),
    ("Origin Detention Penalties (INR)", f"=SUM(Clean_Shipments_Data!${col_map['detention_penalty_inr']}$2:${col_map['detention_penalty_inr']}${n_rows})", "₹#,##0"),
    ("SLA Breach Rebates Paid (INR)", f"=SUM(Clean_Shipments_Data!${col_map['sla_rebate_inr']}$2:${col_map['sla_rebate_inr']}${n_rows})", "₹#,##0"),
    ("Net Shipment Margin (INR)", f"=SUM(Clean_Shipments_Data!${col_map['net_shipment_margin_inr']}$2:${col_map['net_shipment_margin_inr']}${n_rows})", "₹#,##0"),
    ("Net Margin (%)", "=C9/C5", "0.00%"),
    ("Network OTIF Rate (%)", f"=COUNTIF(Clean_Shipments_Data!${col_map['otif_status']}$2:${col_map['otif_status']}${n_rows},\"OTIF_Met\")/C4", "0.00%"),
]

ws_exec["B3"] = "Baseline Network P&L Metric"
ws_exec["C3"] = "Actual Value"
for col in ("B3", "C3"):
    ws_exec[col].font = HEADER_FONT
    ws_exec[col].fill = NAVY_FILL

for idx, (label, formula, num_fmt) in enumerate(kpis, start=4):
    ws_exec[f"B{idx}"] = label
    ws_exec[f"B{idx}"].font = BOLD_FONT
    ws_exec[f"B{idx}"].border = THIN_BORDER
    ws_exec[f"C{idx}"] = formula
    ws_exec[f"C{idx}"].number_format = num_fmt
    ws_exec[f"C{idx}"].border = THIN_BORDER

# Interactive What-If Assumptions Block
ws_exec["E3"] = "What-If Optimization Levers (Editable)"
ws_exec["F3"] = "Target Input"
for col in ("E3", "F3"):
    ws_exec[col].font = HEADER_FONT
    ws_exec[col].fill = NAVY_FILL

levers = [
    ("Dock Appointment Slot Detention Reduction (%)", 0.35, "0.0%"),
    ("Monsoon Buffer & Relay Carrier SLA Rebate Cut (%)", 0.28, "0.0%"),
    ("LTL-to-FTL Consolidation Freight Cost Savings (%)", 0.03, "0.0%"),
]
for idx, (label, val, fmt) in enumerate(levers, start=4):
    ws_exec[f"E{idx}"] = label
    ws_exec[f"E{idx}"].border = THIN_BORDER
    ws_exec[f"F{idx}"] = val
    ws_exec[f"F{idx}"].fill = INPUT_FILL
    ws_exec[f"F{idx}"].font = BOLD_FONT
    ws_exec[f"F{idx}"].number_format = fmt
    ws_exec[f"F{idx}"].border = THIN_BORDER

# Projected Impact Outputs
ws_exec["E8"] = "Projected Financial Impact"
ws_exec["F8"] = "Simulated Value"
for col in ("E8", "F8"):
    ws_exec[col].font = HEADER_FONT
    ws_exec[col].fill = NAVY_FILL

outputs = [
    ("Detention Cost Recovered (INR)", "=C7*F4", "₹#,##0"),
    ("SLA Rebate Leakage Saved (INR)", "=C8*F5", "₹#,##0"),
    ("Linehaul Consolidation Savings (INR)", "=C6*F6", "₹#,##0"),
    ("Total Annualized Margin Lift (INR)", "=SUM(F9:F11)", "₹#,##0"),
    ("Simulated Net Margin (INR)", "=C9+F12", "₹#,##0"),
    ("Simulated Net Margin (%)", "=F13/C5", "0.00%"),
]
for idx, (label, formula, fmt) in enumerate(outputs, start=9):
    ws_exec[f"E{idx}"] = label
    ws_exec[f"E{idx}"].font = BOLD_FONT
    ws_exec[f"E{idx}"].border = THIN_BORDER
    ws_exec[f"F{idx}"] = formula
    ws_exec[f"F{idx}"].fill = ACCENT_FILL
    ws_exec[f"F{idx}"].font = BOLD_FONT
    ws_exec[f"F{idx}"].number_format = fmt
    ws_exec[f"F{idx}"].border = THIN_BORDER

# TAB 2: Hub_Detention_Audit (SUMIFS / AVERAGEIFS)
ws_hub = wb.create_sheet("Hub_Detention_Audit", 1)
hub_headers = [
    "Hub ID", "Hub Name", "Region", "Free Detention (Hrs)", "Rate/Hr (INR)",
    "Outbound Shipments", "Avg Dock Turnaround (Hrs)", "Billable Detention Hrs", "Detention Bleed (INR)"
]
for c_idx, h in enumerate(hub_headers, start=1):
    cell = ws_hub.cell(row=1, column=c_idx, value=h)
    cell.font = HEADER_FONT
    cell.fill = NAVY_FILL

for r_idx, row in enumerate(hubs.itertuples(index=False), start=2):
    ws_hub.cell(r_idx, 1, row.hub_id)
    ws_hub.cell(r_idx, 2, row.hub_name)
    ws_hub.cell(r_idx, 3, row.region)
    ws_hub.cell(r_idx, 4, row.free_detention_hrs).number_format = "0.0"
    ws_hub.cell(r_idx, 5, row.detention_rate_per_hr).number_format = "₹#,##0"
    ws_hub.cell(r_idx, 6, f"=COUNTIF(Clean_Shipments_Data!${col_map['origin_hub_id']}$2:${col_map['origin_hub_id']}${n_rows}, A{r_idx})").number_format = "#,##0"
    ws_hub.cell(r_idx, 7, f"=AVERAGEIF(Clean_Shipments_Data!${col_map['origin_hub_id']}$2:${col_map['origin_hub_id']}${n_rows}, A{r_idx}, Clean_Shipments_Data!${col_map['dock_turnaround_hrs']}$2:${col_map['dock_turnaround_hrs']}${n_rows})").number_format = "0.00"
    ws_hub.cell(r_idx, 8, f"=SUMIF(Clean_Shipments_Data!${col_map['origin_hub_id']}$2:${col_map['origin_hub_id']}${n_rows}, A{r_idx}, Clean_Shipments_Data!${col_map['billable_detention_hrs']}$2:${col_map['billable_detention_hrs']}${n_rows})").number_format = "#,##0.0"
    ws_hub.cell(r_idx, 9, f"=SUMIF(Clean_Shipments_Data!${col_map['origin_hub_id']}$2:${col_map['origin_hub_id']}${n_rows}, A{r_idx}, Clean_Shipments_Data!${col_map['detention_penalty_inr']}$2:${col_map['detention_penalty_inr']}${n_rows})").number_format = "₹#,##0"

# TAB 3: Corridor_SLA_Matrix (SUMIFS / COUNTIFS)
ws_rt = wb.create_sheet("Corridor_SLA_Matrix", 2)
rt_headers = [
    "Route ID", "Corridor Name", "Distance (km)", "SLA Hrs",
    "Total Shipments", "OTIF Rate (%)", "Avg Delay Variance (Hrs)", "SLA Rebates Paid (INR)", "Net Margin (INR)"
]
for c_idx, h in enumerate(rt_headers, start=1):
    cell = ws_rt.cell(row=1, column=c_idx, value=h)
    cell.font = HEADER_FONT
    cell.fill = NAVY_FILL

for r_idx, row in enumerate(routes.itertuples(index=False), start=2):
    ws_rt.cell(r_idx, 1, row.route_id)
    ws_rt.cell(r_idx, 2, row.corridor_name)
    ws_rt.cell(r_idx, 3, row.distance_km).number_format = "#,##0"
    ws_rt.cell(r_idx, 4, row.sla_transit_hrs).number_format = "0.0"
    ws_rt.cell(r_idx, 5, f"=COUNTIF(Clean_Shipments_Data!${col_map['route_id']}$2:${col_map['route_id']}${n_rows}, A{r_idx})").number_format = "#,##0"
    ws_rt.cell(r_idx, 6, f"=COUNTIFS(Clean_Shipments_Data!${col_map['route_id']}$2:${col_map['route_id']}${n_rows}, A{r_idx}, Clean_Shipments_Data!${col_map['otif_status']}$2:${col_map['otif_status']}${n_rows}, \"OTIF_Met\")/E{r_idx}").number_format = "0.00%"
    ws_rt.cell(r_idx, 7, f"=AVERAGEIF(Clean_Shipments_Data!${col_map['route_id']}$2:${col_map['route_id']}${n_rows}, A{r_idx}, Clean_Shipments_Data!${col_map['transit_variance_hrs']}$2:${col_map['transit_variance_hrs']}${n_rows})").number_format = "0.00"
    ws_rt.cell(r_idx, 8, f"=SUMIF(Clean_Shipments_Data!${col_map['route_id']}$2:${col_map['route_id']}${n_rows}, A{r_idx}, Clean_Shipments_Data!${col_map['sla_rebate_inr']}$2:${col_map['sla_rebate_inr']}${n_rows})").number_format = "₹#,##0"
    ws_rt.cell(r_idx, 9, f"=SUMIF(Clean_Shipments_Data!${col_map['route_id']}$2:${col_map['route_id']}${n_rows}, A{r_idx}, Clean_Shipments_Data!${col_map['net_shipment_margin_inr']}$2:${col_map['net_shipment_margin_inr']}${n_rows})").number_format = "₹#,##0"

# Auto-fit column widths across all sheets
for ws in wb.worksheets:
    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=12)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_len + 4, 14), 44)

out_path = "excel_analysis/freight_cost_audit.xlsx"
wb.save(out_path)
print(f"Successfully generated formula-driven workbook: {out_path}")