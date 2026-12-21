# Validation and limitations

## Repository audit status

The [included PBIP](report/NYC%20Taxi%20Real-Time%20Analytics.pbip), Report, and SemanticModel are
stored together, and the PBIP's Report reference and the Report's dataset reference resolve to
sibling project directories in this repository.

- Compose YAML parses successfully.
- The Python automated test suite was run successfully: 8 tests passed and 1 Parquet replay test
  skipped because `pyarrow` was not installed in that test process.
- Docker Compose was available and the `postgres` and `stream-direct` services were built and
  started successfully. At default settings, the stream emitted `Committed 10 events` batches
  and PostgreSQL rolling counts increased.
- No Power BI Desktop validation has occurred in this environment. Desktop rendering,
  connector/Npgsql behavior, credential prompts, DirectQuery, automatic page refresh, and
  `.pbip` opening are therefore not claimed.

## Automated tests

From this project directory:

```powershell
python -m unittest discover -s tests
docker compose config
```

Current tests cover synthetic demo rule categories, stream normalization/invalid handling,
replay fixture behavior, zone keys, and draft integrity/installer behavior. The replay test
requires `pyarrow` and is skipped if the dependency is absent.

The project [requirements.txt](requirements.txt) declares `psycopg`, `pyarrow`, and
`kafka-python`. Docker builds/install them for the container. Optional local replay tests need
the same dependencies installed in the local Python environment.

## What has been exercised

The available environment exercised:

- Docker image build and Compose startup for PostgreSQL and direct streaming;
- PostgreSQL initialization and rolling `fact_trips_live` counts;
- stream commit output;
- Compose configuration parsing;
- Python unit tests.

This audit did not exercise Power BI Desktop. Kafka runtime, Windows PostgreSQL/Npgsql
integration, and published-service refresh behavior may require additional local validation.

## Structural checks

Power BI draft tests cover JSON/PBIR parsing, model and measure references, visual bounds,
interaction/page metadata, installer backup behavior, and nonempty-target refusal. These are
structural checks, not a Power BI engine/schema conformance guarantee.

The finalized project should not be described as Desktop-validated solely because these tests
pass. An operator should open the `.pbip` in a supported Windows Desktop release and report
the exact observed connection/render/refresh result.

## Security and credential limitations

The Compose stack exposes PostgreSQL only on loopback. `taxi_admin` / `taxi_admin_demo` is an
administrative local credential. `taxi_reader` / `taxi_read_demo` is intended for report access
and is granted `SELECT` on `dim_zone` and `fact_trips_live` only. These are local demonstration
credentials, not production secrets.

## Data limitations

No live NYC observations are claimed. Demo records are synthetic. Optional TLC replay requires
a user-supplied TLC Yellow Taxi parquet file and is file-order replay, not reconstruction of
original trip timing or live traffic. Zone labels and heuristics are approximate; anomaly flags
are quality-rule indicators, not fraud labels.

## Windows Desktop acceptance checklist

Until each item has been run and observed, mark it manually:

- [ ] `.pbip` opens with the included Report/SemanticModel siblings.
- [ ] PostgreSQL/Npgsql source resolves and `taxi_reader` authenticates.
- [ ] `FactTripsLive` and `DimZone` are DirectQuery.
- [ ] The `pickup_zone_id`/`zone_id` relationship is active many-to-one/single-direction.
- [ ] Both pages load without missing visual/model fields.
- [ ] 5-second automatic page refresh is enabled if supported and allowed.
- [ ] SQL rolling counts and Desktop values are compared while streaming.
- [ ] A stop/restart check shows counts drain and resume.

Record Desktop version, OS, connector/provider version, and any errors with the acceptance
result. No claim of a successful PBIP open or live dashboard update should be made from this
repository audit alone.
