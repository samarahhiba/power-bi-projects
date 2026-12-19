-- Run with: docker compose exec postgres psql -U taxi_admin -d taxi -f /dev/stdin
SELECT count(*) AS trips_60m,
       COALESCE(sum(last_1m),0) AS trips_1m,
       COALESCE(sum(last_5m),0) AS trips_5m,
       round(COALESCE(sum(total_amount) FILTER (WHERE last_5m=1),0),2) AS total_amount_5m,
       min(age_seconds) AS seconds_since_latest
FROM fact_trips_live;
SELECT event_minute_utc,count(*) AS trips FROM fact_trips_live
GROUP BY event_minute_utc ORDER BY event_minute_utc;
SELECT passenger_count,round(avg(trip_distance),2) AS avg_distance
FROM fact_trips_live WHERE passenger_count>0 GROUP BY passenger_count ORDER BY passenger_count;
SELECT d.zone_name,count(*) AS trips FROM fact_trips_live f JOIN dim_zone d ON f.pickup_zone_id=d.zone_id
GROUP BY d.zone_name ORDER BY trips DESC LIMIT 8;
SELECT event_id,received_at_utc,total_amount,anomaly_reason FROM fact_trips_live
WHERE is_anomaly=1 ORDER BY received_at_utc DESC LIMIT 10;
