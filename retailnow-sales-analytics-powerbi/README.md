# RetailNow | Sales Analytics Dashboard

A Power BI business intelligence project designed to help regional sales managers monitor retail performance, identify underperforming stores, and make data-driven decisions.

## Project Overview

RetailNow operates 25 stores across three regions. This project combines a tactical performance dashboard with analytical tools to help managers compare actual sales with business targets and investigate performance at the company, regional, and store levels.

## Key Features

- **KPI monitoring:** Track total revenue, target achievement, sales growth, units sold, and average discount rate.
- **Performance benchmarking:** Compare store and regional performance against revenue targets.
- **Interactive analysis:** Filter results by region, store, date, and product category.
- **Trend analysis:** Explore sales performance over time.
- **Drill-through analysis:** Investigate individual stores and identify areas requiring corrective action.

## Dashboard Results

| Metric | Result |
| --- | ---: |
| Total revenue | $46.66M |
| Target revenue | $52.65M |
| Target achievement | 88.62% |
| Revenue shortfall | $5.99M |
| Total units sold | 33,896 |
| Average discount rate | 7.56% |

### Key Business Insight

RetailNow achieved approximately 88.62% of its revenue target, indicating a revenue shortfall of $5.99 million. Nagpur Central was identified as an underperforming store, achieving only 57.2% of its target revenue. The dashboard allows managers to investigate this performance gap and compare it with higher-performing stores.

## Tools and Skills

- Microsoft Power BI
- Business intelligence and data visualization
- KPI design and performance benchmarking
- Interactive filtering and drill-through analysis
- Retail sales and trend analysis

## Business Impact

The dashboard is designed to support targeted corrective actions, performance monitoring, and more informed resource allocation. A daily or weekly data refresh could improve the timeliness of insights compared with the previous Excel-based reporting process.

## Project Context

Developed as a business analytics course project in July 2026 using the RetailNow case study.

## Author

Samarah Hiba

## Repository Structure

```text
retailnow-sales-analytics-powerbi/
├── README.md
├── RetailNow_Dashboard.pbix
├── reports/
│   └── Final Dashboard.pdf
└── screenshots/
    └── Dashboard_Preview.png
```

## Standalone reproduction

### Windows prerequisites

- Windows 10/11.
- A Power BI Desktop release that can open and refresh this PBIX.
- The data source or sources used by the saved model. These are not supplied as a standalone
  workbook, CSV, database export, or data dictionary in this repository.
- Network/database credentials only where the saved model prompts for them.

### Open the completed project

1. Copy or download `RetailNow_Dashboard.pbix` and open it in Power BI Desktop.
2. Review the ribbon for model-refresh or source-credential prompts. Do not publish or
   overwrite the report until the expected source is identified.
3. If Desktop shows a missing/changed source, inspect **Transform data > Data source settings**
   and do not substitute unrelated data; refreshes are reproducible only against the RetailNow
   source schema and fields used by the model.
4. After refreshing, compare visuals and KPI values against [Final Dashboard.pdf](reports/Final%20Dashboard.pdf)
   and [Dashboard_Preview.png](screenshots/Dashboard_Preview.png).

Power BI Desktop/PBIX refresh and rendering have not been validated by this repository audit
unless explicitly tested on the target Windows environment. Record the Desktop version and
source/credential errors when reproducing.

### Data source requirements

The repository includes no original RetailNow source files or source connection manifest. An
exact from-source rebuild therefore cannot be independently reproduced from this README alone.
To reconstruct or refresh from source, the owner/user must supply the original case-study
dataset and data dictionary or a faithful export containing at least:

- store identity and region;
- retail sales/revenue and units data;
- date/period fields;
- target revenue or target tables;
- product/category fields used by filters;
- the store/product keys needed to join fact and target/dimension data.

The expected source field names and business grain must be verified against the saved model;
column renaming or a substitute dataset can change measures and totals. The repository's reported
results describe the original case-study/dashboard, not a guarantee that any replacement CSV or
workbook will reproduce them.

If the original source is unavailable, the included PBIX is still viewable as a completed
artifact where supported by Desktop, but an exact standalone refresh or rebuild is not possible
from the files currently committed here.
