"""Independent check of the Report 2 banding, straight from the raw history files.

What it checks
    It rebuilds net sales per item and quarter from the three raw sources
    (Xstore pipe files, NCR sales journal, web order lines), applies the dynamic
    ABC banding (A < 80%, B < 95%, else C, D if net <= 0) and prints, for the
    last 4 quarters: items, sales, sales mix and discount penetration per band,
    plus how many items moved band. The numbers should match the Power BI report.

Author: Samikshya Baniya

How to run
    python validate_bands.py --history-dir "<folder with the history files>"
    python validate_bands.py --history-dir "<folder>" --quarter 2026Q1

    The folder must contain SA_TRAN_ITEM_<year>.psv, NCR_SALES_JOURNAL_<year>.csv
    and WEB_ORDER_LINES_<year>.csv for 2024-2026 (plain or .gz).
    The raw data is not part of this repository.
"""
import argparse, csv, gzip, os, sys, io
from collections import defaultdict
from datetime import date

ap = argparse.ArgumentParser(description="Validate Report 2 banding from raw history files.")
ap.add_argument("--history-dir", default=".", help="folder with the raw history files (default: current folder)")
ap.add_argument("--quarter", default="2026Q1", help="selected quarter, e.g. 2026Q1 (default: 2026Q1)")
args = ap.parse_args()
folder = args.history_dir
def opn(name):
    for n in (name, name + ".gz"):
        p = os.path.join(folder, n)
        if os.path.exists(p):
            return gzip.open(p, "rt", encoding="utf-8-sig") if p.endswith(".gz") else open(p, encoding="utf-8-sig")
    raise FileNotFoundError(name)

def qkey(d): return (d.year, (d.month - 1) // 3 + 1)
sales = defaultdict(float)   # (year, q, item) -> net sales
disc_sales = defaultdict(float)

def add(d, item, qty, price, ext, disc):
    net = ext - disc
    k = (*qkey(d), item)
    sales[k] += net
    if abs(disc) > 0.005: disc_sales[k] += net

for y in (2024, 2025, 2026):
    # Xstore: pipe file with H/T records; exclude voids and post-voids
    with opn(f"SA_TRAN_ITEM_{y}.psv") as fh:
        hdr = None
        for line in fh:
            p = line.rstrip("\n").split("|")
            if p[0] in ("H", "T"): continue
            if hdr is None: hdr = p; continue
            r = dict(zip(hdr, p))
            if r["VOID_FLAG"] == "Y" or r["POST_VOID_FLAG"] == "Y": continue
            try:
                d = date.fromisoformat(r["BUSINESS_DATE"][:10])
                add(d, int(r["ITEM_ID"]), float(r["QTY"]), float(r["UNIT_PRICE"]), float(r["EXTENDED_AMT"]), float(r["DISCOUNT_AMT"]))
            except ValueError: pass
    # NCR: TxnType 1 sale, 2 return (make negative), 3 void
    with opn(f"NCR_SALES_JOURNAL_{y}.csv") as fh:
        for r in csv.DictReader(fh):
            t = r["TxnType"].strip()
            if t == "3": continue
            s = -1 if t == "2" else 1
            try:
                m, dd, yy = r["TxnDate"].split("/")
                d = date(int(yy), int(m), int(dd))
                add(d, int(r["Sku"]), s*float(r["Qty"]), float(r["Price"]), s*float(r["ExtPrice"]), s*float(r["Discount"]))
            except ValueError: pass
    # OMS: cents; only SHIPPED / RETURNED count
    with opn(f"WEB_ORDER_LINES_{y}.csv") as fh:
        for r in csv.DictReader(fh):
            if r["order_status"] not in ("SHIPPED", "RETURNED"): continue
            try:
                b = r["business_date"]; d = date(int(b[:4]), int(b[4:6]), int(b[6:8]))
                q = float(r["qty"]); pr = float(r["unit_price_cents"]) / 100
                add(d, int(r["sku"]), q, pr, q*pr, float(r["discount_cents"]) / 100)
            except ValueError: pass

def bands(year, q):
    items = {k[2]: v for k, v in sales.items() if k[0] == year and k[1] == q}
    total = sum(v for v in items.values() if v > 0)
    res = {}; prev = 0.0
    for it, v in sorted(items.items(), key=lambda x: -x[1]):
        p = prev / total if total else 0
        res[it] = "D" if v <= 0 else ("A" if p < 0.80 else "B" if p < 0.95 else "C")
        prev += max(v, 0)
    return items, res

sel = (int(args.quarter[:4]), int(args.quarter[4:].strip("Qq")))
qs = []
y, q = sel
for _ in range(4):
    qs.insert(0, (y, q)); q -= 1
    if q == 0: y, q = y - 1, 4

print(f"=== REPORT 2 VALIDATION FROM RAW SOURCE FILES (selected quarter {sel[0]} Q{sel[1]}) ===")
for (y, q) in qs:
    items, b = bands(y, q)
    n = len(items); tot = sum(v for v in items.values() if v > 0)
    for band in "ABCD":
        its = [i for i in b if b[i] == band]
        s = sum(items[i] for i in its); ds = sum(disc_sales[(y, q, i)] for i in its)
        print(f"{y} Q{q} | Band {band} | Items: {len(its):4d} ({len(its)/n:6.1%}) | Sales: {s:>16,.2f} | Mix: {s/tot:6.1%} | DiscPen: {(ds/s if s else 0):6.1%}")
    print()
first, last = bands(*qs[0])[1], bands(*qs[-1])[1]
moved = [i for i in first if i in last and first[i] != last[i]]
print(f"Items that moved band between {qs[0][0]} Q{qs[0][1]} and {qs[-1][0]} Q{qs[-1][1]}: {len(moved)}")
