# NYC Taxi Real-Time Analytics | Power BI

A local portfolio project demonstrating streaming operations, SQL analytics, and Power BI DirectQuery. The default pipeline generates **synthetic trip events** in Python, transports them through a genuine streaming/application path, stores them in PostgreSQL, and exposes rolling metrics to Power BI. Optional historical NYC TLC parquet replay is separate and not enabled by default.

**Data disclosure:** synthetic demo records are not live or historical NYC taxi data. They are generated for local demonstration and should not be described as live NYC activity.

## Objective
Demonstrate an end-to-end analytics engineering workflow: event generation, ingestion, deduplication, PostgreSQL views, DirectQuery reporting, and data-quality monitoring.

## Technologies
Python, PostgreSQL 16, Docker Compose, Apache Kafka (optional), Power BI Desktop DirectQuery/DAX.

## Architecture
```mermaid
flowchart LR
    A[Python synthetic generator] -->|direct mode| B[PostgreSQL]
    A -->|optional Kafka mode| C[Kafka]
    C --> D[Kafka consumer]
    D --> B
    B -->|DirectQuery| E[Power BI Desktop]
```

## Dashboard previews
- [Power BI walkthrough video](videos/NYC_Taxi_Power_BI_Walkthrough.mp4)
- [Live Operations](screenshots/Live_Operations.png)
- [Quality & Alerts](screenshots/Quality_and_Alerts.png)
- [Walkthrough PDF](reports/NYC_Taxi_Real_Time_Analytics.pdf)

## Prerequisites
### Windows reproduction
- Windows 10/11
- Docker Desktop with Linux containers and Compose enabled
- Power BI Desktop (manual report setup/validation)
- Git
- Optional: Python 3.12+ for running tests outside containers

The default demonstration requires no external dataset, cloud account, or Fabric subscription.

## Quick start
From PowerShell in this project directory:

```powershell
docker compose up --build -d postgres stream-direct
docker compose ps
docker compose logs -f stream-direct
```

Verify ingestion:

```powershell
docker compose exec postgres psql -U taxi_admin -d taxi -c "SELECT count(*) AS trips, max(source) AS source FROM fact_trips_live;"
```

Expected default source: `demo`. Adjust synthetic event rate with `RATE`, for example:

```powershell
$env:RATE="20"
docker compose up --build -d postgres stream-direct
```

## PostgreSQL connection
The Compose configuration exposes PostgreSQL on `127.0.0.1:5432` only:

| Setting | Local demo value |
| --- | --- |
| Server | `127.0.0.1:5432` |
| Database | `taxi` |
| User | `taxi_admin` |
| Password | `taxi_admin_demo` |

These credentials are local demonstration credentials. They are not secrets and must not be reused or exposed in production. Power BI's PostgreSQL connector may require the Npgsql provider and a Windows-compatible 32/64-bit match.

## Power BI DirectQuery setup
The ready source-controlled project is in [report/](report/) and keeps `NYC Taxi Real-Time Analytics.pbip`, `NYC Taxi Real-Time Analytics.Report/`, and `NYC Taxi Real-Time Analytics.SemanticModel/` together. Reviewed draft sources and the installer remain under `powerbi/draft/` and `powerbi/apply_dashboard.py` for reference/rebuild workflows.

1. Open [report/NYC Taxi Real-Time Analytics.pbip](report/NYC%20Taxi%20Real-Time%20Analytics.pbip) in Windows Power BI Desktop.
2. Confirm the Report artifact and SemanticModel sibling resolve relative to the `.pbip`.
3. Connect the PostgreSQL tables/views using DirectQuery.
4. Use read-only local credentials for development.
5. Import `powerbi/taxi-theme.json` if desired.
6. Enable 5-second automatic page refresh for both report pages under page settings.
7. Validate visuals and refresh behavior manually in Desktop.

Power BI Desktop behavior and Power BI project packaging require Windows/manual verification and cannot be fully validated in Codespaces.

## Optional historical TLC replay
This mode requires an externally downloaded TLC Yellow Taxi parquet file and is not needed for the default demo.

1. Download the desired Yellow Taxi Trip Records parquet from the [NYC TLC data page](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
2. Place it at `data/yellow.parquet`.
3. Run:

```powershell
docker compose stop stream-direct
$env:SOURCE="replay"
$env:RATE="20"
docker compose up --build -d postgres stream-direct
```

Replay timing is file-order streaming, not reconstruction of the original trip-time distribution. Invalid records may be skipped. A taxi-zone lookup CSV is optional and may require additional zone geometry for full mapping.

## Optional Kafka
Stop direct streaming, then run:

```powershell
docker compose stop stream-direct
docker compose --profile kafka up --build -d postgres broker kafka-producer kafka-consumer
docker compose logs -f kafka-consumer
```

The optional Kafka stack is for local demonstration, not production clustering.

## Stop/reset
```powershell
docker compose down
docker compose down -v
```
The `-v` form deletes the local PostgreSQL volume and all stored demo data.

## Tests
```powershell
python -m unittest discover -s tests
docker compose config
```
See [VALIDATION.md](VALIDATION.md) for validation notes.

## Troubleshooting
- **Port 5432 in use:** stop the conflicting local PostgreSQL service or change the Compose host port and Power BI connection.
- **Stream is unhealthy/not inserting:** inspect `docker compose logs stream-direct postgres` and confirm PostgreSQL is healthy.
- **Power BI cannot connect:** verify host access, PostgreSQL/Npgsql installation, credentials, TLS settings, and DirectQuery support.
- **No visible refresh:** confirm automatic page refresh is enabled on every relevant page and that Desktop refresh settings permit it.
- **Replay file not found:** verify `data/yellow.parquet` exists and restart `stream-direct`.
- **Docker build dependency failure:** update Docker Desktop/Compose and rerun `docker compose build --no-cache`.

## Limitations and future improvements
- Synthetic events and approximate zone labels are demonstration data, not authoritative NYC operations.
- Optional TLC replay is historical replay through the local pipeline, not a live feed.
- Power BI project packaging and visual rendering require Windows Desktop validation.
- Future work: secrets/configuration management, production-grade Kafka, schema migrations, observability, official zone geometry, and CI/CD.

## Repository/Power BI status
The ready PBIP, Report, and SemanticModel artifacts are stored together under [report/](report/), with the reviewed draft sources retained under `powerbi/draft/`. Desktop rendering, DirectQuery credentials, refresh behavior, and final report validation remain manual Windows checks.
