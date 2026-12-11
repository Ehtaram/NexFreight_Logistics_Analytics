CREATE SCHEMA IF NOT EXISTS logistics_core;

DROP TABLE IF EXISTS logistics_core.fact_shipments CASCADE;
DROP TABLE IF EXISTS logistics_core.dim_routes CASCADE;
DROP TABLE IF EXISTS logistics_core.dim_carriers CASCADE;
DROP TABLE IF EXISTS logistics_core.dim_hubs CASCADE;
DROP TABLE IF EXISTS logistics_core.dim_date CASCADE;

CREATE TABLE logistics_core.dim_hubs (
    hub_id VARCHAR(16) PRIMARY KEY,
    hub_name VARCHAR(64) NOT NULL,
    region VARCHAR(24) NOT NULL,
    state VARCHAR(32) NOT NULL,
    free_detention_hrs NUMERIC(5,2) NOT NULL,
    detention_rate_per_hr NUMERIC(10,2) NOT NULL
);

CREATE TABLE logistics_core.dim_carriers (
    carrier_id VARCHAR(16) PRIMARY KEY,
    carrier_name VARCHAR(64) NOT NULL,
    service_type VARCHAR(32) NOT NULL,
    base_rate_per_ton_km NUMERIC(8,2) NOT NULL,
    sla_reliability_index NUMERIC(5,2) NOT NULL,
    avg_delay_bias_hrs NUMERIC(5,2) NOT NULL
);

CREATE TABLE logistics_core.dim_routes (
    route_id VARCHAR(16) PRIMARY KEY,
    origin_hub_id VARCHAR(16) NOT NULL REFERENCES logistics_core.dim_hubs(hub_id),
    dest_hub_id VARCHAR(16) NOT NULL REFERENCES logistics_core.dim_hubs(hub_id),
    distance_km INTEGER NOT NULL,
    sla_transit_hrs NUMERIC(6,2) NOT NULL,
    corridor_name VARCHAR(64) NOT NULL
);

CREATE TABLE logistics_core.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    day_of_week VARCHAR(16) NOT NULL,
    month_num INTEGER NOT NULL,
    month_name VARCHAR(16) NOT NULL,
    quarter_label VARCHAR(8) NOT NULL,
    is_monsoon_season BOOLEAN NOT NULL
);

CREATE TABLE logistics_core.fact_shipments (
    shipment_id VARCHAR(20) PRIMARY KEY,
    dispatch_timestamp TIMESTAMP NOT NULL,
    date_key INTEGER NOT NULL REFERENCES logistics_core.dim_date(date_key),
    origin_hub_id VARCHAR(16) NOT NULL REFERENCES logistics_core.dim_hubs(hub_id),
    dest_hub_id VARCHAR(16) NOT NULL REFERENCES logistics_core.dim_hubs(hub_id),
    route_id VARCHAR(16) NOT NULL REFERENCES logistics_core.dim_routes(route_id),
    carrier_id VARCHAR(16) NOT NULL REFERENCES logistics_core.dim_carriers(carrier_id),
    cargo_category VARCHAR(32) NOT NULL,
    truck_capacity_tons NUMERIC(6,2) NOT NULL,
    cargo_weight_tons NUMERIC(6,2) NOT NULL,
    load_factor_pct NUMERIC(5,1) NOT NULL,
    sla_transit_hrs NUMERIC(6,2) NOT NULL,
    actual_transit_hrs NUMERIC(6,2) NOT NULL,
    transit_variance_hrs NUMERIC(6,2) NOT NULL,
    dock_turnaround_hrs NUMERIC(6,2) NOT NULL,
    billable_detention_hrs NUMERIC(6,2) NOT NULL,
    client_freight_rev_inr NUMERIC(12,2) NOT NULL,
    base_carrier_cost_inr NUMERIC(12,2) NOT NULL,
    detention_penalty_inr NUMERIC(12,2) NOT NULL,
    sla_rebate_inr NUMERIC(12,2) NOT NULL,
    net_shipment_margin_inr NUMERIC(12,2) NOT NULL,
    otif_status VARCHAR(20) NOT NULL,
    breach_reason VARCHAR(40) NOT NULL
);

CREATE INDEX idx_shipments_date ON logistics_core.fact_shipments(date_key);
CREATE INDEX idx_shipments_origin ON logistics_core.fact_shipments(origin_hub_id);
CREATE INDEX idx_shipments_route ON logistics_core.fact_shipments(route_id);
CREATE INDEX idx_shipments_carrier ON logistics_core.fact_shipments(carrier_id);