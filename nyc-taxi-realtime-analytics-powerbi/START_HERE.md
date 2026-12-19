# NYC Taxi — Real-Time Analytics | Desktop completion kit

## What has been built

The existing event ingestion stack is preserved; synthetic outlier injection now demonstrates all three quality-rule categories. Added a two-page, editable Power BI report
draft (PBIR), two DirectQuery TMDL table definitions, pickup-zone relationship, 11 DAX measures,
theme, and safe installer for a **blank project created in Power BI Desktop**. The installer
is dry-run by default, refuses nonempty projects and backs up original definitions before
applying. No Fabric trial, cloud account or paid capacity is needed for this local lab.

- **Live Operations:** trips in the last minute, recorded charges and flags over five minutes,
  seconds since latest receipt, trip arrivals by UTC minute, average distance by party size,
  ranked pickup zones and pickup borough distribution.
- **Quality & Alerts:** alert fraction, mean ingestion latency, 5-minute flags, freshness,
  time-series of rule flags, reasons and detailed flagged-trip record table.
- **Model:** FactTripsLive (one unique event, previous 60 minutes) and DimZone (one zone),
  active single-direction many-to-one lookup from fact pickup_zone_id to zone_id.
  Both partitions are DirectQuery using PostgreSQL.Database. Event source defaults to demo;
  use the synchronized source slicer to choose either demo or tlc_replay.

## Step 1 — Start the local live source

Open PowerShell in the extracted project directory:

```powershell
docker compose up --build -d postgres stream-direct
docker compose ps
docker compose exec postgres psql -U taxi_admin -d taxi -c "SELECT source, count(*), sum(last_1m), sum(last_5m) FROM fact_trips_live GROUP BY source;"
```

Wait until at least a handful of trips appear. Docker Desktop must be running.
If the pipeline was previously created, the original PostgreSQL volume remains compatible.
Do not delete it. On first startup, Docker may fetch the image/package dependencies.

## Step 2 — Create the empty Desktop project (one time)

1. In Power BI Desktop (Windows), start a NEW blank report.
2. Use **File > Save As > Power BI Project (*.pbip)**. Save in its own new folder, e.g.
   `report\NYC Taxi Real-Time Analytics.pbip` beneath this extracted kit. If necessary,
   enable Power BI Project and TMDL/PBIR options under File > Options and settings > Options >
   Preview features, then restart Desktop. Recent versions default to enhanced PBIR.
3. Confirm the project directory has a `.Report\definition\pages` folder and a
   `.SemanticModel\definition\model.tmdl` file. Do not use a PBIX or a report with existing data.
4. Close Power BI Desktop so it does not overwrite external source edits.

## Step 3 — Apply the reviewed model and report draft

Open the `powerbi/draft/` folders and review model source, relationships, and page definitions.
From the project's original extraction root, run a dry-run first. Requires Python 3 on
Windows (no third-party Python packages for this installer).

```powershell
py -3 powerbi\apply_dashboard.py ".\report\NYC Taxi Real-Time Analytics.pbip"
```

If the dry-run reports the intended empty project and the correct report/semantic-model directories,
explicitly apply the prepared files:

```powershell
py -3 powerbi\apply_dashboard.py ".\report\NYC Taxi Real-Time Analytics.pbip" --apply
```

If you saved elsewhere, replace the quoted path. The script reports a timestamped backup folder.
Never point it at a valuable existing report. If Desktop rejects the externally authored draft,
close Desktop and restore the backup's ReportDefinition contents into the existing report
definition folder and ModelDefinition contents into the semantic model definition folder.
Do not delete the source database.

## Step 4 — Connect and turn on refresh

Open the Desktop-created .pbip again. If prompted, configure a **Database** credential for
PostgreSQL `localhost:5432`, database `taxi`:

- Local read-only login: `taxi_reader`
- Local demo password: `taxi_read_demo` (not appropriate for production)

In File > Options and settings > Data source settings, edit credentials if the source is listed
but not authorized. Accept an unencrypted connection only for this known local loopback source.
If needed, use Transform Data or Refresh to resolve the local connector credentials, then verify
both tables are in DirectQuery storage mode in Model view. Confirm the pickup-zone relationship
is 1:* and single-direction.

In View > Themes > Browse for themes, choose `powerbi/taxi-theme.json`.

**On both pages:** deselect visuals, open Format page, set Page refresh = On, Fixed interval =
5 seconds. Save. This is intentionally a Desktop setting rather than an unverified refresh
property in the draft. Actual visual updates depend on how long queries take.

## Step 5 — Verify genuine near-real-time operation

- Select demo in Event source. With the stream at 10 trips/sec, the 1-minute count should approach
  roughly 600 after warmup, and freshness should remain low. Compare the values with SQL:
  Read-only query (do not rerun the database initialization script):
  ```powershell
  docker compose exec postgres psql -U taxi_admin -d taxi -c "SELECT source, sum(last_1m) AS trips_1m, sum(last_5m) AS trips_5m, sum(total_amount) FILTER (WHERE last_5m=1) AS charges_5m, sum(is_anomaly) FILTER (WHERE last_5m=1) AS flags_5m, min(age_seconds) AS freshness_s FROM fact_trips_live GROUP BY source;"
  ```
- On Quality & Alerts, check that every listed event is flagged, with most recent receipt first.
- Stop the producer, **not the database**, with `docker compose stop stream-direct`. Freshness
  should rise and trip counts should drain. Restart: `docker compose up -d postgres stream-direct`.
- Confirm the two source selectors stay synchronized. On replay, select tlc_replay; never interpret
  historical replay as today's street demand.
- Run Power BI Performance Analyzer; if refresh queries exceed five seconds, increase the interval
  or reduce the number of visuals. Check that the 60-minute charts use plain UTC datetime, not a date
  hierarchy, and that the pickup-zone chart is Top 8 by trip count.

The previews folder contains illustrative layouts rendered from deterministic synthetic events (not screenshots of Power BI and not live NYC data).

## Evidence and release gate

Local structure and automated tests passed; no Windows Power BI Desktop, Docker engine or live
PostgreSQL connection is available in the build environment. PBIR JSON parses and field bindings,
page geometry, backup, and nonempty-target refusal are tested locally. The official PBIR schema
references are embedded in each source file; full schema and Desktop execution are still required.
The report is a **draft, not a verified .pbix**. No refresh or publishing was performed.

If the Power BI plugin is installed in your Windows work environment, run its
`Invoke-PowerBIUnifiedReview.ps1 -Path "<Desktop project folder>"` after applying and reopening
the report, and inspect offline and live results before treating it as final.

See [README.md](README.md) for historical replay, zone lookup, Kafka, and stopping the stack.
See [VALIDATION.md](VALIDATION.md) for test coverage and limitations.

Microsoft references:
- https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report
- https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview
- https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-automatic-page-refresh
- https://learn.microsoft.com/en-us/power-query/connectors/postgresql
