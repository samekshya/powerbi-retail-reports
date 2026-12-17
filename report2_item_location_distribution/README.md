# Report 2 – Item and Location Distribution

Submitted 9 Dec 2026 (Assignment 2). Author: Samikshya Baniya.

**Purpose:** show how items split into performance bands (A/B/C/D) and how those bands are spread across item attributes and locations, and how items move between bands over time.

## Pages
1. **Item Performance Distribution** – pick a dimension with the field parameter `Dimension` (9 options). Show Count or % with the `Display Mode` switch. A reset-filters button clears all selections.
2. **Quarterly Distribution Report** – 100% stacked column for the last 4 quarters, an L4Q (last 4 quarters) matrix, and a band-movers table. Bookmarks switch between Graphical and Tabular views.
3. **Item Sales Detail** (hidden drill-through) – sales lines for the chosen item group. It only shows when a real drill context exists, guarded by `[Drill Context OK]`.

## Screenshots
![Item distribution – count](screenshots/page1_item_distribution_count.png)
![Item distribution – percent](screenshots/page1_item_distribution_percent.png)
![Quarterly distribution](screenshots/page2_quarterly_distribution.png)
![Drill-through](screenshots/page3_drillthrough.png)
![Validation output](screenshots/source_validation_output.png)

## Model additions (on top of Report 1's model)
- `ITEM_ATTR` – 736 items with Department, Class, Subclass, Size, Colour; one-to-many to `DIM_ITEM` on `ITEM_ID`.
- Disconnected tables `Performance Band`, `Display Mode`, `Quarter Axis` (they drive slicers and axes but are not related to the facts).
- Measure folder **R2 Banding**.

## Banding method (dynamic ABC)
1. Rank items by Net Sales, highest first, in whatever filter is applied.
2. For each item, take the share of total sales made by all higher-ranked items.
3. Share below 80% = **A**, below 95% = **B**, otherwise **C**. Net sales of zero or less = **D**.

The band is a measure, not a stored column, so it changes with the filters (quarter, region, department…).

## Key measures
| Measure | Idea |
|---|---|
| Item Band | the ranking and 80/95% rule above, for one item |
| Items per Band / Items % per Band | number and share of items in each band |
| Net Sales per Band / Sales Mix % | sales and share of sales per band |
| Discounted Net Sales / Discount Penetration | share of net sales that had a discount |
| Band Value | returns Count or % depending on the `Display Mode` choice |
| Band A/B/C/D Value | the same, fixed to one band, for the chart series |
| Item Band First Q / Last Q / Item Moved Band | band in the first and last of the 4 quarters, and whether it changed |
| Dimension Label, Mode Label, Title … | dynamic chart titles |
| Drill Context OK | 1 only if a drill-through filter is present |

## Design decisions
- **Band as a measure.** Why: it must react to slicers; a stored column would be fixed.
- **Field parameter for the dimension.** Why: one chart serves 9 attributes instead of 9 charts.
- **Disconnected band and mode tables.** Why: every band must show even when it has no items (shown as 0), and the mode switch must not filter data.
- **Guard on the drill-through page.** Why: without it the page shows all 7.6M lines when opened directly.
- **Bookmarks for Graphical/Tabular.** Why: same data, two ways to read it.

## Verified numbers (2026 Q1)
- Items A / B / C / D = **246 / 211 / 225 / 0** (682 items with sales).
- Sales Mix: Band A **80.07%**, A + B **95.04%**.
- Discount penetration **18.27%**.
- **27** items moved band between 2025 Q2 and 2026 Q1.

## How validate_bands.py was used
`validate_bands.py` rebuilds the banding from the raw history files (Xstore, NCR and web-order extracts), without using Power BI. Its result matches the report exactly (for example Band A 2026 Q1 net sales = 24,288,112.95). Details are in [validation.md](validation.md).

```
python validate_bands.py --history-dir "<folder with the history files>" --quarter 2026Q1
```
The raw data is not in this repository.

## Notes
- The `ITEM_ATTR` table was loaded from a local CSV (`item_attributes.csv`) that is not included. Its path in the model is my local path.
- The report cannot be refreshed any more because the Snowflake trial has expired.
