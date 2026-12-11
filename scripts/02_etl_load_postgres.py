import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

PG_USER = "postgres"
PG_PASSWORD = "YOUR_DB_PASSWORD"
PG_HOST = "localhost"
PG_PORT = "5432"
PG_DB = "nexfreight_db"


def load_table(cur, table_name, df):
    cols = ", ".join(df.columns)
    rows = [tuple(x) for x in df.to_numpy()]
    execute_values(cur, f"INSERT INTO {table_name} ({cols}) VALUES %s", rows)


def main():
    raw_df = pd.read_csv("data/nexfreight_raw_shipments.csv")
    df = raw_df.drop_duplicates(subset=["shipment_id"], keep="first").copy()
    df["dispatch_timestamp"] = pd.to_datetime(df["dispatch_timestamp"])
    df["date_key"] = df["dispatch_timestamp"].dt.strftime("%Y%m%d").astype(int)
    df["transit_variance_hrs"] = (df["actual_transit_hrs"] - df["sla_transit_hrs"]).round(2)
    df.to_csv("data/nexfreight_cleaned_shipments.csv", index=False)

    dates = pd.to_datetime(df["dispatch_timestamp"].dt.date.unique()).sort_values()
    dim_date = pd.DataFrame({
        "date_key": dates.strftime("%Y%m%d").astype(int),
        "full_date": dates.date,
        "day_of_week": dates.strftime("%A"),
        "month_num": dates.month,
        "month_name": dates.strftime("%B"),
        "quarter_label": [f"Q{(m - 1) // 3 + 1}" for m in dates.month],
        "is_monsoon_season": dates.month.isin([7, 8, 9]),
    })

    dim_hubs = pd.read_csv("data/dim_hubs.csv")
    dim_carriers = pd.read_csv("data/dim_carriers.csv")
    dim_routes = pd.read_csv("data/dim_routes.csv")

    fact_cols = [
        "shipment_id", "dispatch_timestamp", "date_key", "origin_hub_id",
        "dest_hub_id", "route_id", "carrier_id", "cargo_category",
        "truck_capacity_tons", "cargo_weight_tons", "load_factor_pct",
        "sla_transit_hrs", "actual_transit_hrs", "transit_variance_hrs",
        "dock_turnaround_hrs", "billable_detention_hrs", "client_freight_rev_inr",
        "base_carrier_cost_inr", "detention_penalty_inr", "sla_rebate_inr",
        "net_shipment_margin_inr", "otif_status", "breach_reason",
    ]

    conn = psycopg2.connect(
        dbname=PG_DB, user=PG_USER, password=PG_PASSWORD, host=PG_HOST, port=PG_PORT
    )
    with conn, conn.cursor() as cur:
        load_table(cur, "logistics_core.dim_hubs", dim_hubs)
        load_table(cur, "logistics_core.dim_carriers", dim_carriers)
        load_table(cur, "logistics_core.dim_routes", dim_routes)
        load_table(cur, "logistics_core.dim_date", dim_date)
        load_table(cur, "logistics_core.fact_shipments", df[fact_cols])
    conn.close()

    print(f"Loaded {len(df)} cleaned shipments into {PG_DB}.")


if __name__ == "__main__":
    main()