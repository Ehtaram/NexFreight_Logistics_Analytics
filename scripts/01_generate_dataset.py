import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd


def build_freight_dataset(n_rows=6840, seed=108):
    rng = np.random.default_rng(seed)

    hubs = [
        ("HUB_MUM", "Bhiwandi_WH", "West", "Maharashtra", 4.0, 950.0),
        ("HUB_DEL", "Gurugram_WH", "North", "Haryana", 4.0, 900.0),
        ("HUB_BLR", "Bengaluru_WH", "South", "Karnataka", 4.0, 850.0),
        ("HUB_CHN", "Chennai_WH", "South", "Tamil Nadu", 4.0, 800.0),
        ("HUB_KOL", "Kolkata_WH", "East", "West Bengal", 4.0, 750.0),
        ("HUB_HYD", "Hyderabad_WH", "South", "Telangana", 4.0, 800.0),
    ]
    hub_df = pd.DataFrame(
        hubs,
        columns=[
            "hub_id",
            "hub_name",
            "region",
            "state",
            "free_detention_hrs",
            "detention_rate_per_hr",
        ],
    )

    carriers = [
        ("CAR_01", "BlueDart_B2B", "Express_FTL", 4.45, 0.94, 1.0),
        ("CAR_02", "Delhivery_Freight", "Part_Truckload", 3.85, 0.89, 2.5),
        ("CAR_03", "Rivigo_Linehaul", "Relay_FTL", 4.10, 0.92, 1.5),
        ("CAR_04", "Safexpress_Cargo", "Surface_LTL", 3.60, 0.84, 4.2),
        ("CAR_05", "Gati_KWE", "Surface_LTL", 3.45, 0.81, 5.1),
    ]
    carrier_df = pd.DataFrame(
        carriers,
        columns=[
            "carrier_id",
            "carrier_name",
            "service_type",
            "base_rate_per_ton_km",
            "sla_reliability_index",
            "avg_delay_bias_hrs",
        ],
    )

    corridor_specs = [
        ("RT_01", "HUB_MUM", "HUB_DEL", 1415, 36.0, "NH48_North_Corridor"),
        ("RT_02", "HUB_MUM", "HUB_BLR", 985, 26.0, "NH48_Deccan_Link"),
        ("RT_03", "HUB_MUM", "HUB_KOL", 1960, 52.0, "NH53_East_Artery"),
        ("RT_04", "HUB_MUM", "HUB_HYD", 710, 20.0, "NH65_Central_Link"),
        ("RT_05", "HUB_DEL", "HUB_MUM", 1415, 36.0, "NH48_West_Return"),
        ("RT_06", "HUB_DEL", "HUB_BLR", 2150, 56.0, "NH44_North_South"),
        ("RT_07", "HUB_DEL", "HUB_KOL", 1530, 40.0, "NH19_Gangetic_Belt"),
        ("RT_08", "HUB_DEL", "HUB_HYD", 1580, 42.0, "NH44_Mid_South"),
        ("RT_09", "HUB_BLR", "HUB_CHN", 350, 11.0, "NH48_Southern_Express"),
        ("RT_10", "HUB_BLR", "HUB_HYD", 575, 16.0, "NH44_Tech_Triangle"),
        ("RT_11", "HUB_BLR", "HUB_MUM", 985, 26.0, "NH48_Konkan_Up"),
        ("RT_12", "HUB_CHN", "HUB_KOL", 1665, 44.0, "NH16_Coastal_Trunk"),
        ("RT_13", "HUB_CHN", "HUB_HYD", 625, 18.0, "NH16_Coromandel"),
        ("RT_14", "HUB_KOL", "HUB_DEL", 1530, 40.0, "NH19_Westbound"),
        ("RT_15", "HUB_KOL", "HUB_HYD", 1490, 39.0, "NH16_East_Deccan"),
        ("RT_16", "HUB_HYD", "HUB_MUM", 710, 20.0, "NH65_Westbound"),
    ]
    route_df = pd.DataFrame(
        corridor_specs,
        columns=[
            "route_id",
            "origin_hub_id",
            "dest_hub_id",
            "distance_km",
            "sla_transit_hrs",
            "corridor_name",
        ],
    )

    categories = ["Electronics_HighValue", "FMCG_Packaged", "Pharma_ColdChain", "Apparel_Retail", "Industrial_Auto"]
    cat_weights = [0.22, 0.28, 0.16, 0.20, 0.14]

    start_dt = datetime(2026, 4, 1)
    dispatch_offsets = rng.integers(0, 183 * 24, size=n_rows)
    dispatch_ts = [start_dt + timedelta(hours=int(h)) for h in dispatch_offsets]

    route_indices = rng.choice(len(route_df), size=n_rows)
    carrier_indices = rng.choice(len(carrier_df), size=n_rows, p=[0.20, 0.25, 0.18, 0.20, 0.17])
    cargo_cats = rng.choice(categories, size=n_rows, p=cat_weights)

    truck_capacities = rng.choice([9.0, 16.0, 22.0], size=n_rows, p=[0.30, 0.45, 0.25])
    load_factors = np.clip(rng.normal(0.74, 0.16, size=n_rows), 0.35, 1.00)
    cargo_weight_tons = np.round(truck_capacities * load_factors, 2)

    records = []
    for i in range(n_rows):
        rt = route_df.iloc[route_indices[i]]
        cr = carrier_df.iloc[carrier_indices[i]]
        orig_hub = hub_df.loc[hub_df["hub_id"] == rt["origin_hub_id"]].iloc[0]
        dest_hub = hub_df.loc[hub_df["hub_id"] == rt["dest_hub_id"]].iloc[0]

        dt = dispatch_ts[i]
        month_num = dt.month
        hour_num = dt.hour
        cat = cargo_cats[i]
        cap = truck_capacities[i]
        wt = cargo_weight_tons[i]
        lf = round(wt / cap, 3)

        is_monsoon = month_num in (7, 8, 9)
        is_bottleneck_corridor = rt["route_id"] in ("RT_03", "RT_06", "RT_12")

        transit_noise = rng.normal(-1.2, 2.8)
        monsoon_drag = rng.uniform(3.0, 8.5) if (is_monsoon and is_bottleneck_corridor) else (rng.uniform(0.5, 3.0) if is_monsoon else 0.0)
        carrier_drag = cr["avg_delay_bias_hrs"] * rng.uniform(0.3, 1.1)
        actual_transit_hrs = max(rt["sla_transit_hrs"] * 0.82, rt["sla_transit_hrs"] + transit_noise + monsoon_drag + carrier_drag)
        actual_transit_hrs = round(actual_transit_hrs, 2)

        congested_origin = orig_hub["hub_id"] in ("HUB_MUM", "HUB_DEL")
        peak_gate_window = 17 <= hour_num <= 22
        base_dock_hrs = rng.gamma(2.2, 1.25)
        if congested_origin:
            base_dock_hrs += rng.uniform(1.4, 3.6)
        if peak_gate_window:
            base_dock_hrs += rng.uniform(0.8, 2.2)
        if rng.random() < 0.025:
            base_dock_hrs += rng.uniform(14.0, 26.0)
        dock_turnaround_hrs = round(base_dock_hrs, 2)

        billable_detention_hrs = max(0.0, round(dock_turnaround_hrs - orig_hub["free_detention_hrs"], 2))
        detention_penalty_inr = round(billable_detention_hrs * orig_hub["detention_rate_per_hr"], 2)

        billed_tons = max(wt, cap * 0.72) if cr["service_type"].endswith("FTL") else wt
        base_freight_cost = billed_tons * rt["distance_km"] * cr["base_rate_per_ton_km"]
        fuel_surcharge = base_freight_cost * (0.14 if is_monsoon else 0.11)
        total_carrier_cost_inr = round(base_freight_cost + fuel_surcharge + detention_penalty_inr, 2)

        cat_margin_mult = {
            "Electronics_HighValue": 1.34,
            "Pharma_ColdChain": 1.38,
            "Industrial_Auto": 1.26,
            "Apparel_Retail": 1.24,
            "FMCG_Packaged": 1.19,
        }[cat]
        client_freight_rev_inr = round(wt * rt["distance_km"] * cr["base_rate_per_ton_km"] * 1.12 * cat_margin_mult, 2)

        sla_breach = actual_transit_hrs > rt["sla_transit_hrs"]
        delay_hrs = max(0.0, round(actual_transit_hrs - rt["sla_transit_hrs"], 2))
        sla_rebate_inr = round(min(client_freight_rev_inr * 0.18, delay_hrs * 420.0), 2) if sla_breach else 0.0

        damaged_in_transit = rng.random() < (0.048 if cr["carrier_id"] in ("CAR_04", "CAR_05") else 0.014)
        otif_status = "OTIF_Met" if (not sla_breach and not damaged_in_transit) else "OTIF_Breached"

        net_shipment_margin_inr = round(client_freight_rev_inr - total_carrier_cost_inr - sla_rebate_inr, 2)

        if not sla_breach and not damaged_in_transit:
            breach_reason = "NONE"
        elif damaged_in_transit:
            breach_reason = "CARGO_DAMAGE_SHORTAGE"
        elif billable_detention_hrs > 2.5:
            breach_reason = "ORIGIN_DOCK_DETENTION"
        elif is_monsoon and is_bottleneck_corridor:
            breach_reason = "HIGHWAY_WEATHER_CONGESTION"
        else:
            breach_reason = "CARRIER_LINEHAUL_DELAY"

        records.append(
            {
                "shipment_id": f"SHP_{100001 + i}",
                "dispatch_timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "origin_hub_id": orig_hub["hub_id"],
                "origin_hub_name": orig_hub["hub_name"],
                "dest_hub_id": dest_hub["hub_id"],
                "dest_hub_name": dest_hub["hub_name"],
                "route_id": rt["route_id"],
                "corridor_name": rt["corridor_name"],
                "distance_km": rt["distance_km"],
                "carrier_id": cr["carrier_id"],
                "carrier_name": cr["carrier_name"],
                "service_type": cr["service_type"],
                "cargo_category": cat,
                "truck_capacity_tons": cap,
                "cargo_weight_tons": wt,
                "load_factor_pct": round(lf * 100, 1),
                "sla_transit_hrs": rt["sla_transit_hrs"],
                "actual_transit_hrs": actual_transit_hrs,
                "dock_turnaround_hrs": dock_turnaround_hrs,
                "billable_detention_hrs": billable_detention_hrs,
                "client_freight_rev_inr": client_freight_rev_inr,
                "base_carrier_cost_inr": round(base_freight_cost + fuel_surcharge, 2),
                "detention_penalty_inr": detention_penalty_inr,
                "sla_rebate_inr": sla_rebate_inr,
                "net_shipment_margin_inr": net_shipment_margin_inr,
                "otif_status": otif_status,
                "breach_reason": breach_reason,
            }
        )

    shipments_df = pd.DataFrame(records)
    dup_sample = shipments_df.sample(n=40, random_state=seed)
    raw_df = pd.concat([shipments_df, dup_sample], ignore_index=True)

    os.makedirs("data", exist_ok=True)
    raw_df.to_csv("data/nexfreight_raw_shipments.csv", index=False)
    hub_df.to_csv("data/dim_hubs.csv", index=False)
    carrier_df.to_csv("data/dim_carriers.csv", index=False)
    route_df.to_csv("data/dim_routes.csv", index=False)

    print(f"Generated raw shipments: {len(raw_df)} rows (includes 40 duplicate EDI pings)")
    print(f"Unique shipments: {shipments_df['shipment_id'].nunique()}")
    print(f"Total Freight Revenue: INR {shipments_df['client_freight_rev_inr'].sum():,.2f}")
    print(f"Total Detention Penalties: INR {shipments_df['detention_penalty_inr'].sum():,.2f}")
    print(f"Total SLA Rebates: INR {shipments_df['sla_rebate_inr'].sum():,.2f}")
    print(f"Net Shipment Margin: INR {shipments_df['net_shipment_margin_inr'].sum():,.2f}")
    print(f"OTIF Rate: {(shipments_df['otif_status'] == 'OTIF_Met').mean() * 100:.2f}%")


if __name__ == "__main__":
    build_freight_dataset()