# NYC Taxi — Real-Time Analytics

## Default workflow: open the included PBIP

The finalized, source-controlled Power BI project is under [report/](report/). Keep these
sibling artifacts together:

- [report/NYC Taxi Real-Time Analytics.pbip](report/NYC%20Taxi%20Real-Time%20Analytics.pbip)
- [report/NYC Taxi Real-Time Analytics.Report/](report/NYC%20Taxi%20Real-Time%20Analytics.Report/)
- [report/NYC Taxi Real-Time Analytics.SemanticModel/](report/NYC%20Taxi%20Real-Time%20Analytics.SemanticModel/)

Open the `.pbip` in Windows Power BI Desktop. The project is the default starting point; the
draft under `powerbi/draft/` is retained only for an optional rebuild.

## Windows prerequisites

- Windows 10/11.
- Docker Desktop with Linux containers and Docker Compose enabled.
- A supported 64-bit Windows Power BI Desktop release capable of opening PBIP/TMDL/PBIR projects.
  Enable the relevant project/TMDL/PBIR preview options if your Desktop release requires them.
- PostgreSQL/Power Query Npgsql connector support for the Windows architecture used by Desktop.
- Git and, for optional local Python tests, Python 3.12+.

Power BI Desktop and Docker Desktop require a Windows host for the documented workflow. This
repository does not establish that the included PBIP opens, renders, connects, or refreshes
without Desktop validation. No Power BI Desktop validation is claimed until performed by the
operator in their Windows environment.

## 1. Start the local stream

From PowerShell in this project directory:

```powershell
docker compose up --build -d postgres stream-direct
docker compose ps
```

Wait for `postgres` to become healthy and `stream-direct` to run. Stream output should contain
lines like `Committed 10 events` at the default 10 events/sec. The demo may take a few seconds
to appear after startup.

Check rolling database output:

```powershell
docker compose exec postgres psql -U taxi_admin -d taxi -c "SELECT source, count(*) AS total, sum(last_1m) AS last_1m, sum(last_5m) AS last_5m FROM fact_trips_live GROUP BY source;"
```

The default `demo` source should produce increasing totals and approximately 10 events/sec
while running (short startup, scheduling, and warm-up intervals affect exact values).

## 2. Open and connect the existing PBIP

1. Open `report\NYC Taxi Real-Time Analytics.pbip` in Power BI Desktop.
2. If credentials are requested, use **Database** authentication for server
   `127.0.0.1:5432`, database `taxi`.
3. Use the read-only local account `taxi_reader` with local demo password `taxi_read_demo`.
   `taxi_reader` is granted `SELECT` only on `dim_zone` and `fact_trips_live`; it cannot be used
   for pipeline administration or trip-row deletion.
4. The `taxi_admin` / `taxi_admin_demo` account is for Compose, schema initialization, and
   pipeline administration—not for normal report access. Both passwords are local development
   demonstration credentials, not secrets; do not reuse or expose them in production.
5. Accept an unencrypted connection only for this known loopback source. Configure the same
   host/database/user settings in Power Query/Data source settings if Desktop prompts again.
6. In Model view, confirm `FactTripsLive` and `DimZone` are DirectQuery, and that the active
   `pickup_zone_id` to `zone_id` relationship is many-to-one/single-direction.

Power BI Desktop may require the matching Npgsql PostgreSQL provider. If the included project
cannot resolve or opens with missing sources, record the exact Desktop/connector error rather
than assuming the project is valid.

## 3. Configure and verify updates

Import [powerbi/taxi-theme.json](powerbi/taxi-theme.json) if desired. On each report page, open
page formatting and enable Automatic page refresh at a fixed interval of 5 seconds if supported
by your Desktop mode and version. Save after configuration.

Do not rely on visual appearance alone: compare the report with SQL and observe a running
producer.

```powershell
docker compose exec postgres psql -U taxi_admin -d taxi -c "SELECT source, sum(last_1m) AS trips_1m, sum(last_5m) AS trips_5m, max(age_seconds) AS max_age_s FROM fact_trips_live GROUP BY source;"
```

With the default stream running, verify:

- the stream log continues to show committed batches;
- SQL totals and recent-window counts change or remain consistent with elapsed time;
- report cards/table values refresh after the configured interval;
- the latest receipt/freshness indicator advances while the source is running;
- stopping and restarting the stream has the expected drain/restart behavior.

To test stop/restart:

```powershell
docker compose stop stream-direct
docker compose exec postgres psql -U taxi_admin -d taxi -c "SELECT source, sum(last_1m) AS trips_1m, sum(last_5m) AS trips_5m, max(age_seconds) AS max_age_s FROM fact_trips_live GROUP BY source;"
docker compose up -d postgres stream-direct
```

After stopping, window counts should drain and freshness/age should rise. Restarting should
resume commits and eventually increase recent-window counts again. Network, query, and Desktop
refresh timings may make the exact visual change interval non-immediate.

## Optional: rebuild from drafts

The reviewed draft and installer are optional and should not replace the included PBIP in the
normal workflow.

1. Create and save a blank PBIP in Power BI Desktop.
2. Review [powerbi/draft/](powerbi/draft/) and close Desktop.
3. Run the installer dry run:

   ```powershell
   py -3 powerbi\apply_dashboard.py ".\path\to\blank.pbip"
   ```

4. Apply only after the dry run points to an intended blank project:

   ```powershell
   py -3 powerbi\apply_dashboard.py ".\path\to\blank.pbip" --apply
   ```

The installer requires Python 3 and creates timestamped backups. It refuses nonempty targets.
Never point it at a valuable existing report.

## Optional TLC replay

Replay requires an externally obtained Yellow Taxi parquet file and is not needed for the demo.
Place the file at `data\yellow.parquet`, then:

```powershell
docker compose stop stream-direct
$env:SOURCE="replay"
$env:RATE="20"
docker compose up --build -d postgres stream-direct
```

Replay is file-order streaming, not reconstruction of original trip timing or a claim of live
NYC activity.

See [README.md](README.md), [VALIDATION.md](VALIDATION.md), and [data/README.md](data/README.md).
