# Power BI model wizard — reviewed design draft
Evidence: local schema/design; no PBIP or Power BI Desktop validation yet.

Purpose: Monitor recent taxi trip activity, demand by pickup zone, fare anomalies and ingestion freshness.
Grain: FactTripsLive = one emitted trip, deduplicated by event_id, only latest 60 minutes.
DimZone = one pickup zone per zone_id. Rename PostgreSQL objects fact_trips_live -> FactTripsLive, dim_zone -> DimZone.
Relationship: DimZone[zone_id] 1 -> * FactTripsLive[pickup_zone_id], active, single-direction (DimZone filters fact).
All source columns use DirectQuery. No derived DAX calculated columns are needed. Zone 0 handles unknowns.
Dropoff IDs are present but no active dropoff relationship; create a separate role-playing dimension if needed.
No RLS: local single-user demo with read-only database role; define viewer roles before multi-user deployment.
Data contract: non-null unique event_id; non-null valid normalized zone IDs; valid nonnegative finite distances and totals;
passenger count nullable; negative payment corrections excluded; fixed-rate replay, not live street telemetry.
Time: SQL rolling windows are based on receiving timestamp (UTC); historical pickup is preserved separately.
KPI owner for all measures: analyst/project author (confirm before institutional use).
SLO target: refresh every 5 seconds; freshness <= 15 seconds while producer runs (target, not measured guarantee).
DAX: see measures.dax. Format currency USD, distances two decimals, alert rate percent, latency ms.
Pages: Live Operations, Quality & Alerts; see PDF for exact charts/field mappings.
Security: no public publishing; local dev only; passwords in compose are demo values, replace for real deployments.
