-- 1. Executive Network P&L & OTIF Summary
WITH network_summary AS (
    SELECT
        COUNT(shipment_id) AS total_shipments,
        ROUND(SUM(client_freight_rev_inr), 2) AS total_freight_revenue_inr,
        ROUND(SUM(base_carrier_cost_inr), 2) AS total_base_carrier_cost_inr,
        ROUND(SUM(detention_penalty_inr), 2) AS total_detention_penalty_inr,
        ROUND(SUM(sla_rebate_inr), 2) AS total_sla_rebate_inr,
        ROUND(SUM(net_shipment_margin_inr), 2) AS net_shipment_margin_inr,
        ROUND(100.0 * SUM(net_shipment_margin_inr) / NULLIF(SUM(client_freight_rev_inr), 0), 2) AS net_margin_pct,
        ROUND(100.0 * COUNT(*) FILTER (WHERE otif_status = 'OTIF_Met') / NULLIF(COUNT(*), 0), 2) AS otif_rate_pct,
        ROUND(AVG(load_factor_pct), 2) AS avg_truck_load_factor_pct
    FROM logistics_core.fact_shipments
)
SELECT * FROM network_summary;


-- 2. Origin Hub Dock Turnaround & Detention Bleed Analysis
SELECT
    h.hub_id,
    h.hub_name,
    h.region,
    COUNT(f.shipment_id) AS outbound_shipments,
    ROUND(AVG(f.dock_turnaround_hrs), 2) AS avg_dock_turnaround_hrs,
    ROUND(PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY f.dock_turnaround_hrs)::NUMERIC, 2) AS p90_dock_hrs,
    COUNT(*) FILTER (WHERE f.billable_detention_hrs > 0) AS detained_shipments,
    ROUND(100.0 * COUNT(*) FILTER (WHERE f.billable_detention_hrs > 0) / NULLIF(COUNT(*), 0), 2) AS detention_incident_pct,
    ROUND(SUM(f.billable_detention_hrs), 1) AS total_billable_detention_hrs,
    ROUND(SUM(f.detention_penalty_inr), 2) AS total_detention_bleed_inr,
    ROUND(100.0 * SUM(f.detention_penalty_inr) / NULLIF(SUM(SUM(f.detention_penalty_inr)) OVER (), 0), 2) AS share_of_network_detention_pct
FROM logistics_core.fact_shipments f
JOIN logistics_core.dim_hubs h
    ON f.origin_hub_id = h.hub_id
GROUP BY h.hub_id, h.hub_name, h.region
ORDER BY total_detention_bleed_inr DESC;


-- 3. Corridor SLA Bottleneck & Rebate Leakage Ranking
SELECT
    r.route_id,
    r.corridor_name,
    oh.hub_name AS origin_hub,
    dh.hub_name AS destination_hub,
    r.distance_km,
    r.sla_transit_hrs,
    COUNT(f.shipment_id) AS total_shipments,
    ROUND(AVG(f.actual_transit_hrs), 2) AS avg_actual_transit_hrs,
    ROUND(AVG(f.transit_variance_hrs), 2) AS avg_delay_variance_hrs,
    ROUND(100.0 * COUNT(*) FILTER (WHERE f.otif_status = 'OTIF_Met') / NULLIF(COUNT(*), 0), 2) AS corridor_otif_pct,
    ROUND(SUM(f.sla_rebate_inr), 2) AS total_sla_rebate_inr,
    ROUND(SUM(f.net_shipment_margin_inr), 2) AS net_margin_inr
FROM logistics_core.fact_shipments f
JOIN logistics_core.dim_routes r
    ON f.route_id = r.route_id
JOIN logistics_core.dim_hubs oh
    ON r.origin_hub_id = oh.hub_id
JOIN logistics_core.dim_hubs dh
    ON r.dest_hub_id = dh.hub_id
GROUP BY r.route_id, r.corridor_name, oh.hub_name, dh.hub_name, r.distance_km, r.sla_transit_hrs
ORDER BY total_sla_rebate_inr DESC;


-- 4. Carrier Reliability, Damage Claim Rate & Effective Cost per Ton-Km
SELECT
    c.carrier_id,
    c.carrier_name,
    c.service_type,
    COUNT(f.shipment_id) AS shipments_handled,
    ROUND(100.0 * COUNT(*) FILTER (WHERE f.otif_status = 'OTIF_Met') / NULLIF(COUNT(*), 0), 2) AS otif_pct,
    ROUND(100.0 * COUNT(*) FILTER (WHERE f.breach_reason = 'CARGO_DAMAGE_SHORTAGE') / NULLIF(COUNT(*), 0), 2) AS damage_claim_rate_pct,
    ROUND(AVG(f.transit_variance_hrs), 2) AS avg_transit_variance_hrs,
    ROUND(SUM(f.base_carrier_cost_inr + f.detention_penalty_inr) / NULLIF(SUM(f.cargo_weight_tons * r.distance_km), 0), 2) AS effective_cost_per_ton_km,
    ROUND(SUM(f.sla_rebate_inr), 2) AS sla_rebates_triggered_inr,
    ROUND(SUM(f.net_shipment_margin_inr), 2) AS net_margin_generated_inr,
    DENSE_RANK() OVER (ORDER BY (100.0 * COUNT(*) FILTER (WHERE f.otif_status = 'OTIF_Met') / NULLIF(COUNT(*), 0)) DESC) AS reliability_rank
FROM logistics_core.fact_shipments f
JOIN logistics_core.dim_carriers c
    ON f.carrier_id = c.carrier_id
JOIN logistics_core.dim_routes r
    ON f.route_id = r.route_id
GROUP BY c.carrier_id, c.carrier_name, c.service_type
ORDER BY reliability_rank;


-- 5. Monthly Trend & Monsoon Seasonality Stress Test
SELECT
    d.month_num,
    d.month_name,
    d.is_monsoon_season,
    COUNT(f.shipment_id) AS total_shipments,
    ROUND(100.0 * COUNT(*) FILTER (WHERE f.otif_status = 'OTIF_Met') / NULLIF(COUNT(*), 0), 2) AS monthly_otif_pct,
    ROUND(AVG(f.transit_variance_hrs), 2) AS avg_delay_hrs,
    ROUND(SUM(f.detention_penalty_inr), 2) AS detention_penalty_inr,
    ROUND(SUM(f.sla_rebate_inr), 2) AS sla_rebate_inr,
    ROUND(SUM(f.net_shipment_margin_inr), 2) AS net_margin_inr
FROM logistics_core.fact_shipments f
JOIN logistics_core.dim_date d
    ON f.date_key = d.date_key
GROUP BY d.month_num, d.month_name, d.is_monsoon_season
ORDER BY d.month_num;


-- 6. Truck Load-Factor Band Unit Economics
SELECT
    CASE
        WHEN f.load_factor_pct < 60.0 THEN 'Underutilized (<60%)'
        WHEN f.load_factor_pct BETWEEN 60.0 AND 79.9 THEN 'Moderate (60% - 79.9%)'
        ELSE 'Optimal (>=80%)'
    END AS load_utilization_band,
    COUNT(f.shipment_id) AS shipment_count,
    ROUND(AVG(f.load_factor_pct), 2) AS avg_load_factor_pct,
    ROUND(SUM(f.base_carrier_cost_inr) / NULLIF(SUM(f.cargo_weight_tons * r.distance_km), 0), 2) AS unit_cost_per_ton_km,
    ROUND(AVG(f.net_shipment_margin_inr), 2) AS avg_margin_per_shipment_inr,
    ROUND(100.0 * SUM(f.net_shipment_margin_inr) / NULLIF(SUM(f.client_freight_rev_inr), 0), 2) AS band_net_margin_pct
FROM logistics_core.fact_shipments f
JOIN logistics_core.dim_routes r
    ON f.route_id = r.route_id
GROUP BY 1
ORDER BY avg_load_factor_pct;