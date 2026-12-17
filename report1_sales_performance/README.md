# Report 1 – Sales Performance Dashboard

Submitted 1 Dec 2026 (Assignment 1). Author: Samikshya Baniya.

**Purpose:** let a trading manager see how the current quarter is going compared with the same days last year, and spot which areas drive the change.

## Pages
1. **QTD Trading Dashboard** – quarter-to-date KPIs (Net Sales, Units, Transactions, ABV, UPT, Discount %), each with a year-over-year change, label and colour.
2. **Running Total** – cumulative sales through the quarter, this year against last year (head-to-head). Both lines stop at the last day that has sales.

## Screenshots
![QTD Trading Dashboard](screenshots/01_qtd_trading_dashboard.png)
![Running Total](screenshots/02_running_total.png)

(Screenshots are added by hand. If an image shows as broken, it has not been added yet.)

## Key measures (in `_Measures.tmdl`)
| Measure | Idea |
|---|---|
| Gross Sales | quantity × unit price, summed row by row |
| Discount | Gross Sales minus actual sales amount |
| Net Sales | Gross Sales − Discount |
| Units, Transactioncount | quantity sold and number of distinct transactions |
| ABV / UPT | Net Sales per transaction / Units per transaction |
| Discount % | Discount divided by Gross Sales |
| Last Sales Date | latest day that has any sales, used to cut off the comparison |
| Net Sales PY (and Units, ABV, UPT… PY) | same measure for the matching dates last year, found through `DIM_DAY[PY Date]` |
| … YoY, YoY % | difference and % change versus last year |
| … YoY Label / Colour | text and colour for the KPI card (grey with "No PY data" when last year is blank) |
| Net Sales RT / Net Sales PY RT | running total from quarter start to each date; blank after the last sales day |

## Design decisions
- **Compare only up to the last sales day.** Why: comparing a part quarter with a full last-year quarter would make every YoY number look bad.
- **Prior-year dates come from the calendar table.** Why: the 4-5-4 calendar does not line up with calendar dates, so "same day last year" must be looked up, not computed.
- **Running-total lines stop at the last sales day.** Why: a flat line into the future would look like zero sales.
- **Labels and colours are measures.** Why: the card text and colour change with the data and with a neutral band for tiny changes.
- **Import mode.** Why: fast visuals, and the source is a static Gold schema.

The report cannot be refreshed any more because the Snowflake trial has expired.
