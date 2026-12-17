# Report 2 – Item and Location Distribution: validation

Author: Samikshya Baniya · Ycotek Data Engineering bootcamp, Module 3
Project: `report2_item_location_distribution.pbip` (Power BI Project, Import mode)

## 1. Data used
- Semantic model reused from Report 1 (Gold layer `RETAIL_DW`, imported before the Snowflake trial expired):
  - FCT_SALES: 7,597,405 sales lines, 1 Jan 2024 – 24 Nov 2026, Net Sales 447,552,548.50.
  - DIM_DAY with calendar quarters, ISO weeks and Quarter Index.
  - DIM_ITEM → DIM_SUBCATG → DIM_CATG, and DIM_LOCN → DIM_DISTRICT → DIM_REGN.
- New table ITEM_ATTR (736 items) built from the RMS item master, class and subclass files of the history extract. It adds Department, Class, Subclass, Size (DIFF_1) and Colour (DIFF_2). It is related one-to-many to DIM_ITEM on ITEM_ID, and all 736 IDs match.
- No Snowflake table was refreshed for this report. ITEM_ATTR was loaded from the local CSV.

## 2. Banding method (dynamic segmentation)
- Items in the current filter context are ranked by Net Sales, highest first.
- For each item, PrevShare = Net Sales of all higher-ranked items ÷ total positive Net Sales.
  - Band A if PrevShare < 80%, i.e. the items making up the first 80% of cumulative Net Sales.
  - Band B if PrevShare < 95%, the next 15%.
  - Band C otherwise, the remaining 5%.
  - Band D if the item's Net Sales are zero or negative.
- The band is a measure, not a stored column, so it recalculates for whatever is filtered (period, department, district, location type and so on).

## 3. Checks (Quarter 2026 Q1, run as DAX queries against the model)

| Check | Expected | Result |
|---|---|---|
| Items A + B + C + D = items with sales | equal | 246 + 211 + 225 + 0 = 682 = 682 ✔ |
| Items % per band sums to 100% | 100% | 36.07% + 30.94% + 32.99% = 100% ✔ |
| Band A Sales Mix % | ≈ 80% | 80.07% ✔ |
| Band A + B Sales Mix % | ≈ 95% | 95.04% ✔ |
| % sums to 100% within each category (Dimension = Department) | 100% per department | all 14 departments ✔ |
| Band recalculates in filter context | an item can change band | "Northline Classic Towel" is Band B chain-wide and Band A within one district ✔ |
| Last 4 quarters for 2026 Q1 | 2025 Q2 – 2026 Q1 | 2025 Q2, 2025 Q3, 2025 Q4, 2026 Q1 ✔ |
| Discount Penetration within 0–1 | 0 ≤ x ≤ 1 | 18.27% ✔ |
| Items that moved band (2025 Q2 → 2026 Q1) | From ≠ To only | 27 items, none with From = To ✔ |
| Item accounting | movers + same band + no band in one quarter = all items | 27 + 655 + 54 = 736 ✔ |
| Drill-through guard | no rows without a drill context | [Drill Context OK] = 0 with no filter, 1 with an item filter ✔ |
| Drill-through sample | lines for one item | "Fieldwork Heavy Dress Shirt White Sz L": 216 lines in 2026 Q1, 3,132 all time ✔ |

## 4. Independent check from the raw source files (`validate_bands.py`)
The script reads the original history extracts (Xstore `SA_TRAN_ITEM_*.psv`, NCR `NCR_SALES_JOURNAL_*.csv`, OMS `WEB_ORDER_LINES_*.csv`) directly, without Snowflake or Power BI. It applies the same cleaning rules as the ETL (voids excluded; NCR returns made negative; only SHIPPED/RETURNED web orders; cents → dollars; net = extended − discount) and the same banding rule. Output for 2026 Q1 and the three quarters before it:

| Quarter | Band A items | Band B items | Band C items | Band A Net Sales | Power BI |
|---|---|---|---|---|---|
| 2025 Q2 | 246 | 210 | 226 | 29,107,437.38 | matches ✔ |
| 2025 Q3 | 246 | 211 | 225 | 30,670,418.06 | matches ✔ |
| 2025 Q4 | 246 | 212 | 224 | 44,743,587.66 | matches ✔ |
| 2026 Q1 | 246 | 211 | 225 | 24,288,112.95 | matches ✔ (24.29M) |

Also matching: 2026 Q1 Band B 4,542,680.33 and Band C 1,504,299.63; Discount Penetration 18.3% / 18.2% / 18.2%; 27 items moved band between 2025 Q2 and 2026 Q1. Screenshot: `screenshots/source_validation_output.png`.

Run: `python validate_bands.py "<folder with the history files>" 2026 Q1`

## 5. Notes and decisions
- **Band D shows 0.** No item had zero or negative Net Sales in the last four quarters of the data. The 42 items in the wireframe are mock data.
- **"Unknown" department (8 items).** These are items sold under a department code that is missing from the item master. They are shown rather than hidden, so totals reconcile to FCT_SALES.
- **Items are identified by ID, not description.** 736 item IDs share 731 descriptions, so grouping by name alone would merge 5 items and drop one mover from the migration table. The movers table therefore includes Item ID.
- **Discount Penetration** = Net Sales on lines carrying a discount (gross ≠ net) ÷ Net Sales.
- **Drill-through performance guard.** The Item Sales Detail page lists transaction lines with a per-line band. Opened without a drill-through filter, that would mean 7.6M rows, so the table is filtered by [Drill Context OK] = 1 and shows guidance text instead.
- **Gross and Discount** are derived in the model (Gross = Σ qty × unit price, Discount = Gross − Net), validated in Report 1 against the vendor control totals (0.003% variance on Net Sales).

## 6. Pages
1. Item Performance Distribution: Dimension field parameter (Total, Department, Class, Subclass, Size, Colour, Region, District, Location Type), Count / % toggle, clustered column chart, stacked bar (Sales Mix % with Discount Penetration in tooltips), table grid, drill down Department → Class → Subclass → Item, Reset filters button.
2. Quarterly Distribution Report: 100% stacked column of bands over the last 4 quarters, selected-quarter band summary, last-4-quarters band matrix, items that moved band (highlighted), Graphical / Tabular toggle (bookmarks), Count / % toggle, Reset filters.
3. Item Sales Detail (hidden, drill-through): filters passed in, record count, transaction-line table with Performance Band, Back button.
