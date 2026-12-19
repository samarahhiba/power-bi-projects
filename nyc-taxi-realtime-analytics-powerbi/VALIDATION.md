# Validation and limitations

- Local Python tests passed: normalization, invalid distances/fare handling, zone keys, anomaly rules,
  timestamps, batch sizes, and actual Parquet decoding using a three-row fabricated fixture.
- Compose YAML parses. It was not executed in this environment because Docker is not installed.
- SQL tested in a PostgreSQL-compatible WASM database engine: 40 inserted events plus 20 repeated
  IDs resulted in 40 unique trips. Changing one receipt time to 3 minutes ago and another to
  61 minutes ago returned 39 recent trips, 38 in the one-minute window and 39 in the five-minute
  window. Diagnostic SQL queries ran. The report account could SELECT but not DELETE trip rows.
  The database-name-only GRANT was adapted to the WASM engine's default test DB.
- TCP PostgreSQL + psycopg integration, Kafka broker/producer/consumer runtime, and actual Desktop
  DirectQuery and page refresh have not been exercised here. Follow the PDF acceptance steps.
- Power BI model, measures, connector declaration and visual plan are drafts; no fabricated PBIX or PBIP.
  The plugin wizard script cannot execute here because PowerShell is absent. To run it in an environment
  that includes the plugin script and PowerShell, supply model-source.json to
  New-PowerBIModelWizard.ps1 using -ProjectName TaxiRealTime -DataSourceConfigPath and -Initialize.
  Review and replace its generic source/measure drafts using the exact schema and DAX in this folder.
  Create and save a PBIP in Power BI Desktop before applying any reviewed drafts.
- No actual live NYC observations are claimed. Demo data are synthetic; official historical mode replays
  user-supplied records, not original event timing or real-time traffic. Rule flags are heuristics, not fraud labels.

## Dashboard completion kit — added evidence

- This version adds the reviewed-source drafts under powerbi/draft, including 2 DirectQuery
  tables, 11 measures, the active pickup-zone relationship, 2 PBIR pages and 21 native visual
  containers (cards, charts, table, slicers and text).
- New local checks: schema-column and DAX measure references resolve against the generated model;
  every visual is inside its page and no visual rectangles overlap; page metadata and interaction
  IDs resolve; installer dry-run does not write, apply backs up the original blank definitions,
  and a second attempt refuses a now-nonempty project. These are structural tests, not a
  Power BI engine or schema parser.
- Current run: 8 passing tests, 1 skipped Parquet test (pyarrow not installed here).
- Still needed: user-created blank PBIP with PBIR/TMDL; explicit review/application; PostgreSQL
  credentials; theme import; enabling 5-second Automatic Page Refresh on both pages; review in
  Windows Desktop, SQL/KPI comparisons and stop/restart test. PowerShell is not installed here,
  so the plugin's Model Wizard and Unified Review PowerShell scripts could not be executed.
- Original pipeline transport and SQL remain intact. Synthetic demo generation now exercises all three outlier reason categories at the same approximate combined flag injection rate (3.5%). The original report guidance
  above referred to an earlier version with no report draft. No actual PBIP or PBIX is included.

Current local test suite: 9 total, 8 pass, 1 skipped (missing pyarrow).
