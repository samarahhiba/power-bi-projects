Optional: download a Yellow Taxi Trip Records parquet file from the official NYC TLC page
https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
and rename it yellow.parquet. Demo mode needs no download. Also optional: download
the Taxi Zone Lookup Table (CSV) on that page as taxi_zone_lookup.csv, then run
docker compose run --rm stream-direct python stream.py zones
to populate official zone names. This does not supply zone geometry.
