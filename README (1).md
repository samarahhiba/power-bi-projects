# Power BI Projects

A portfolio of interactive Power BI reports and analytics projects, covering business intelligence, data modeling, operational monitoring, and real-time data engineering.

## Projects

| Project | Focus | Technologies |
| --- | --- | --- |
| [RetailNow Sales Analytics](./retailnow-sales-analytics-powerbi/) | Retail sales and business performance analysis | Power BI, DAX |
| [NYC Taxi Real-Time Analytics](./nyc-taxi-realtime-analytics-powerbi/) | Streaming operational KPIs and data quality monitoring using synthetic taxi events | Power BI DirectQuery, Python, PostgreSQL, Docker Compose |

## Repository Structure

```text
power-bi-projects/
├── README.md
├── retailnow-sales-analytics-powerbi/
│   ├── README.md
│   ├── RetailNow_Dashboard.pbix
│   ├── reports/
│   │   └── Final Dashboard.pdf
│   └── screenshots/
│       └── Dashboard_Preview.png
└── nyc-taxi-realtime-analytics-powerbi/
    ├── README.md
    ├── .gitignore
    ├── Dockerfile
    ├── compose.yaml
    ├── requirements.txt
    ├── stream.py
    ├── data/
    ├── sql/
    ├── tests/
    ├── powerbi/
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

## About the projects

The RetailNow project focuses on business reporting. The NYC Taxi project demonstrates an actual local streaming and analytics pipeline using simulated taxi events rather than live NYC taxi activity. Its values change as events are ingested and queried, and historical TLC replay is available as an optional extension.

Power BI project files are intended to be opened with Power BI Desktop on Windows. PDFs and screenshots provide static views for visitors who do not have Power BI Desktop installed.
