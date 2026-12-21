# Power BI Projects

A portfolio repository for business intelligence, data modeling, operational monitoring, and streaming analytics projects.

## Projects

| Project | Overview | Technologies |
| --- | --- | --- |
| [RetailNow Sales Analytics](retailnow-sales-analytics-powerbi/) | Retail sales and business performance reporting | Power BI, DAX |
| [NYC Taxi Real-Time Analytics](nyc-taxi-realtime-analytics-powerbi/) | Local streaming operations and data-quality monitoring | Python, PostgreSQL, Docker Compose, Power BI DirectQuery |

## Synthetic data disclosure

The NYC Taxi project processes **synthetic trip events through a genuine local streaming pipeline**. Synthetic demo records are not live, current, or historical NYC taxi data unless the optional TLC replay mode is explicitly used. No external dataset or cloud service is required for the default demonstration.

## Architecture

```mermaid
flowchart LR
    A[Synthetic Python event generator] -->|Direct or Kafka| B[PostgreSQL]
    B -->|DirectQuery| C[Power BI Desktop]
    D[Optional TLC parquet] -. optional replay .-> A
```

## NYC Taxi dashboard

- [Live Operations screenshot](nyc-taxi-realtime-analytics-powerbi/screenshots/Live_Operations.png)
- [Quality & Alerts screenshot](nyc-taxi-realtime-analytics-powerbi/screenshots/Quality_and_Alerts.png)
- [Walkthrough PDF](nyc-taxi-realtime-analytics-powerbi/reports/NYC_Taxi_Real_Time_Analytics.pdf)
- [Detailed reproduction guide](nyc-taxi-realtime-analytics-powerbi/README.md)

## Reproduce locally

On Windows, install Git and Docker Desktop, clone the repository, and follow the NYC project README:

```powershell
git clone https://github.com/samarahhiba/power-bi-projects.git
cd power-bi-projects/nyc-taxi-realtime-analytics-powerbi
docker compose up --build -d postgres stream-direct
docker compose ps
docker compose logs -f stream-direct
```

Stop containers with `docker compose down`; use `docker compose down -v` only when intentionally deleting local PostgreSQL data.

## Repository structure

```text
power-bi-projects/
├── .gitignore
├── README.md
├── retailnow-sales-analytics-powerbi/
│   ├── README.md
│   ├── RetailNow_Dashboard.pbix
│   ├── reports/
│   │   └── Final Dashboard.pdf
│   └── screenshots/
│       └── Dashboard_Preview.png
└── nyc-taxi-realtime-analytics-powerbi/
    ├── .gitignore
    ├── README.md
    ├── START_HERE.md
    ├── VALIDATION.md
    ├── Dockerfile
    ├── compose.yaml
    ├── requirements.txt
    ├── stream.py
    ├── data/README.md
    ├── sql/
    ├── tests/
    ├── powerbi/
    │   ├── apply_dashboard.py
    │   ├── build_drafts.py
    │   ├── measures.dax
    │   ├── model-design.md
    │   ├── model-source.json
    │   ├── render_preview.py
    │   ├── taxi-theme.json
    │   └── draft/
    │       ├── report/pages/
    │       └── model/
    ├── report/
    │   ├── NYC Taxi Real-Time Analytics.pbip
    │   ├── NYC Taxi Real-Time Analytics.Report/
    │   └── NYC Taxi Real-Time Analytics.SemanticModel/
    ├── reports/
    │   └── NYC_Taxi_Real_Time_Analytics.pdf
    └── screenshots/
        ├── Live_Operations.png
        └── Quality_and_Alerts.png
```

## Power BI artifact status

The ready, source-controlled Power BI project is under [nyc-taxi-realtime-analytics-powerbi/report](nyc-taxi-realtime-analytics-powerbi/report/): `NYC Taxi Real-Time Analytics.pbip`, `NYC Taxi Real-Time Analytics.Report/`, and `NYC Taxi Real-Time Analytics.SemanticModel/` remain together so their relative references are preserved. Power BI Desktop visual rendering, DirectQuery connectivity, credentials, and automatic refresh still require Windows/manual verification.

## Troubleshooting

- Docker Compose: run `docker compose config` to validate the project and `docker compose logs` to inspect failures.
- PostgreSQL: confirm the container is healthy and port `5432` is available.
- Power BI: DirectQuery, PostgreSQL provider, automatic refresh, and visual validation require Windows Power BI Desktop.
- Optional replay: external TLC data is not required for the default demo.

## Professional use

Power BI Desktop files and PDFs are static artifacts; local Docker data is ephemeral unless the PostgreSQL volume is retained. Demo credentials are intentionally local and must not be reused in production.
