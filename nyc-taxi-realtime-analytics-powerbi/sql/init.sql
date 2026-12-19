SET TIME ZONE 'UTC';
CREATE TABLE dim_zone (
    zone_id integer PRIMARY KEY,
    zone_name text NOT NULL,
    borough text NOT NULL DEFAULT 'Unknown',
    latitude double precision,
    longitude double precision
);
INSERT INTO dim_zone(zone_id,zone_name)
SELECT id, 'Zone ' || id FROM generate_series(0,265) AS id;
UPDATE dim_zone AS d SET zone_name = z.name, borough = z.borough,
    latitude = z.lat, longitude = z.lon
FROM (VALUES
  (132,'JFK Airport','Queens',40.6413,-73.7781),
  (138,'LaGuardia Airport','Queens',40.7769,-73.8740),
  (161,'Midtown Center','Manhattan',40.7549,-73.9840),
  (230,'Times Sq / Theater District','Manhattan',40.7580,-73.9855),
  (237,'Upper East Side South','Manhattan',40.7650,-73.9630),
  (186,'Penn Station / Madison Sq West','Manhattan',40.7506,-73.9935),
  (79,'East Village','Manhattan',40.7265,-73.9815),
  (43,'Central Park','Manhattan',40.7829,-73.9654)
) AS z(id,name,borough,lat,lon) WHERE d.zone_id=z.id;
CREATE TABLE trip_events (
    event_id uuid PRIMARY KEY,
    emitted_at timestamptz NOT NULL,
    received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    original_pickup text,
    source text NOT NULL CHECK(source IN ('demo','tlc_replay')),
    pickup_zone_id integer NOT NULL REFERENCES dim_zone(zone_id),
    dropoff_zone_id integer NOT NULL REFERENCES dim_zone(zone_id),
    passenger_count integer CHECK(passenger_count BETWEEN 0 AND 9),
    trip_distance numeric(10,2) NOT NULL CHECK(trip_distance >= 0),
    total_amount numeric(10,2) NOT NULL CHECK(total_amount >= 0),
    anomaly_reason text,
    is_anomaly integer GENERATED ALWAYS AS (CASE WHEN anomaly_reason IS NULL THEN 0 ELSE 1 END) STORED
);
CREATE INDEX trip_received_idx ON trip_events(received_at);
CREATE INDEX trip_zone_idx ON trip_events(pickup_zone_id,received_at);
-- UTC timestamps without timezone for unambiguous reporting in Desktop.
CREATE VIEW fact_trips_live AS
SELECT event_id::text AS event_id,
       emitted_at AT TIME ZONE 'UTC' AS emitted_at_utc,
       received_at AT TIME ZONE 'UTC' AS received_at_utc,
       date_trunc('minute',received_at AT TIME ZONE 'UTC') AS event_minute_utc,
       original_pickup,source,pickup_zone_id,dropoff_zone_id,passenger_count,
       trip_distance,total_amount,is_anomaly,anomaly_reason,
       CASE WHEN received_at >= CURRENT_TIMESTAMP - INTERVAL '1 minute' THEN 1 ELSE 0 END AS last_1m,
       CASE WHEN received_at >= CURRENT_TIMESTAMP - INTERVAL '5 minutes' THEN 1 ELSE 0 END AS last_5m,
       GREATEST(0,EXTRACT(EPOCH FROM CURRENT_TIMESTAMP-received_at))::double precision AS age_seconds,
       GREATEST(0,EXTRACT(EPOCH FROM received_at-emitted_at)*1000)::double precision AS ingestion_latency_ms
FROM trip_events
WHERE received_at >= CURRENT_TIMESTAMP - INTERVAL '60 minutes';
CREATE ROLE taxi_reader LOGIN PASSWORD 'taxi_read_demo';
GRANT CONNECT ON DATABASE taxi TO taxi_reader;
GRANT USAGE ON SCHEMA public TO taxi_reader;
GRANT SELECT ON dim_zone,fact_trips_live TO taxi_reader;
