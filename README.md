# Power BI reports – Ycotek bootcamp Module 3

Author: Samikshya Baniya (GitHub: samekshya)
Course: Ycotek Data Engineering bootcamp, Module 3: Analytics (Power BI)

This repository holds my two Power BI reports. Both are saved as Power BI Projects (`.pbip`), so the report and the data model are plain text files that work well with Git.

| Report | Folder | What it shows |
|---|---|---|
| 1. Sales Performance Dashboard | [report1_sales_performance](report1_sales_performance/) | Quarter-to-date trading numbers and a running total against last year |
| 2. Item and Location Distribution | [report2_item_location_distribution](report2_item_location_distribution/) | How items split into performance bands (A/B/C/D), by item and location attributes |

## The data model (same idea in both reports)
- **Source:** the Gold layer (`RETAIL_DW`) in Snowflake, built by my Module 2 pipeline.
- **Star schema:** one fact table (`FCT_SALES`, 7,597,405 sales lines from 1 Jan 2024 to 24 Nov 2026, Net Sales 447,552,548.50) with dimensions for day, item, category, location, district and region.
- **Calendar:** a retail 4-5-4 fiscal calendar (`DIM_DAY`), with quarter start/end, prior-year date and quarter index.
- **Mode:** Import. The data is loaded into the report file, not queried live.

## How to open
1. Install Power BI Desktop (use a recent version with the Power BI Project / PBIR preview features on).
2. Open Power BI Desktop, then File > Open report > Browse, and pick the `.pbip` file inside a report folder.

## Important note
The data cache is not included (size + data). The Snowflake trial behind it has expired, so the visuals will be empty when opened; see screenshots.

## What is in the repo
- `.pbip` – the project entry file.
- `*.Report` – pages and visuals.
- `*.SemanticModel` – tables, relationships and DAX measures (TMDL text files).
- `screenshots/` – pictures of the finished pages.
- Report 2 also has `validation.md` and `validate_bands.py` (an independent check of the numbers).

The root `.gitignore` keeps data caches (`cache.abf`), `.pbix` files and raw data files (`.csv`, `.gz`) out of Git.
