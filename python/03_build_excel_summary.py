"""
Step 3: build the Excel summary workbook.
Every number on the Summary sheet is a live formula (SUMIFS / COUNTIFS)
pointing at the Data sheet, so it updates if the data changes.

    python python/03_build_excel_summary.py
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.utils import get_column_letter

df = pd.read_csv("data/cleaned/orders_clean.csv", parse_dates=["Date"])
n = len(df)
last = n + 1  # last row on Data sheet

FONT = "Arial"
head_fill = PatternFill("solid", start_color="1F3864")
head_font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
body = Font(name=FONT, size=10)
bold = Font(name=FONT, size=10, bold=True)
title = Font(name=FONT, size=14, bold=True)
thin = Side(style="thin", color="BFBFBF")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()

# ---------------- Data sheet ----------------
ws = wb.active
ws.title = "Data"
ws.append(list(df.columns))
for row in df.itertuples(index=False):
    ws.append([v.to_pydatetime() if isinstance(v, pd.Timestamp) else v for v in row])
for c in ws[1]:
    c.font, c.fill = head_font, head_fill
    c.alignment = Alignment(horizontal="center")
for r in ws.iter_rows(min_row=2):
    for c in r:
        c.font = body
for r in range(2, last + 1):
    ws.cell(r, 2).number_format = "yyyy-mm-dd"
    ws.cell(r, 6).number_format = "#,##0.00"
    ws.cell(r, 14).number_format = "#,##0.00"
    ws.cell(r, 20).number_format = "#,##0.00"
for i, col in enumerate(df.columns, 1):
    ws.column_dimensions[get_column_letter(i)].width = max(12, min(22, len(col) + 4))
ws.freeze_panes = "A2"
ws.auto_filter.ref = f"A1:{get_column_letter(len(df.columns))}{last}"

# short names for the ranges used in formulas
def rng(col):
    return f"Data!${col}$2:${col}${last}"
PROD, PAY, STAT, COUP, REF = rng("D"), rng("H"), rng("I"), rng("L"), rng("M")
TOTAL, YEAR, MONTH, ISREV, NET = rng("N"), rng("O"), rng("P"), rng("S"), rng("T")

# ---------------- Summary sheet ----------------
s = wb.create_sheet("Summary", 0)
s["A1"] = "Online Store Orders - Summary"
s["A1"].font = title
s["A2"] = ("Net revenue = TotalPrice of orders that were not Cancelled or Returned. "
           "Pending orders are included.")
s["A2"].font = Font(name=FONT, size=9, italic=True)

def header(row, labels, col=1):
    for i, t in enumerate(labels):
        c = s.cell(row, col + i, t)
        c.font, c.fill, c.border = head_font, head_fill, box
        c.alignment = Alignment(horizontal="center", wrap_text=True)

def put(row, col, val, fmt=None, font=body):
    c = s.cell(row, col, val)
    c.font, c.border = font, box
    if fmt:
        c.number_format = fmt
    return c

MONEY, INT, PCT = "#,##0.00", "#,##0", "0.0%"

# --- KPI block ---
header(4, ["KPI", "Value"])
kpis = [
    ("Total orders",      f"=COUNTA({rng('A')})", INT),
    ("Gross sales",       f"=SUM({TOTAL})", MONEY),
    ("Net revenue",       f"=SUM({NET})", MONEY),
    ("Avg order value (successful orders)", "=B7/SUMPRODUCT(" + ISREV + ")", MONEY),
    ("Cancelled orders",  f'=COUNTIF({STAT},"Cancelled")', INT),
    ("Returned orders",   f'=COUNTIF({STAT},"Returned")', INT),
    ("Cancellation rate", "=B9/B5", PCT),
    ("Return rate",       "=B10/B5", PCT),
    ("Revenue lost to cancel/return", "=B6-B7", MONEY),
]
for i, (lab, f, fmt) in enumerate(kpis):
    put(5 + i, 1, lab)
    put(5 + i, 2, f, fmt)
# note: rows 5..13

def block(start, label, items, crit_range):
    header(start, [label, "Orders", "Net revenue", "Share of net revenue", "Cancel %", "Return %"])
    for i, it in enumerate(items):
        r = start + 1 + i
        put(r, 1, it)
        put(r, 2, f"=COUNTIF({crit_range},$A{r})", INT)
        put(r, 3, f"=SUMIFS({NET},{crit_range},$A{r})", MONEY)
        put(r, 4, f"=C{r}/$B$7", PCT)
        put(r, 5, f'=COUNTIFS({crit_range},$A{r},{STAT},"Cancelled")/B{r}', PCT)
        put(r, 6, f'=COUNTIFS({crit_range},$A{r},{STAT},"Returned")/B{r}', PCT)
    return start + 1, start + len(items)

products = sorted(df["Product"].unique())
p1, p2 = block(16, "Product", products, PROD)
refs = sorted(df["ReferralSource"].unique())
r1, r2 = block(p2 + 3, "Referral source", refs, REF)
pays = sorted(df["PaymentMethod"].unique())
y1, y2 = block(r2 + 3, "Payment method", pays, PAY)
coups = sorted(df["CouponCode"].unique())
c1, c2 = block(y2 + 3, "Coupon", coups, COUP)

# --- monthly table ---
mstart = c2 + 3
header(mstart, ["Year", "Month", "Net revenue", "MoM change %"])
months = df[["Year", "Month"]].drop_duplicates().sort_values(["Year", "Month"]).values.tolist()
for i, (y, m) in enumerate(months):
    r = mstart + 1 + i
    put(r, 1, int(y))
    put(r, 2, int(m))
    put(r, 3, f"=SUMIFS({NET},{YEAR},A{r},{MONTH},B{r})", MONEY)
    if i == 0:
        put(r, 4, "")
    else:
        put(r, 4, f"=IF(C{r-1}=0,\"\",(C{r}-C{r-1})/C{r-1})", PCT)
m1, m2 = mstart + 1, mstart + len(months)

s.column_dimensions["A"].width = 36
for col in "BCDEF":
    s.column_dimensions[col].width = 16
s.freeze_panes = "A4"

# ---------------- charts ----------------
def style(ch, t, w=16, h=7.5):
    ch.title = t
    ch.width, ch.height = w, h
    ch.roundedCorners = False
    ch.legend = None
    ch.x_axis.delete = False
    ch.y_axis.delete = False

bar = BarChart()
bar.type = "bar"
style(bar, "Net revenue by product")
bar.add_data(Reference(s, min_col=3, min_row=p1 - 1, max_row=p2), titles_from_data=True)
bar.set_categories(Reference(s, min_col=1, min_row=p1, max_row=p2))
s.add_chart(bar, "H4")

bar2 = BarChart()
style(bar2, "Net revenue by referral source")
bar2.add_data(Reference(s, min_col=3, min_row=r1 - 1, max_row=r2), titles_from_data=True)
bar2.set_categories(Reference(s, min_col=1, min_row=r1, max_row=r2))
s.add_chart(bar2, "H20")

line = LineChart()
style(line, "Monthly net revenue", w=24)
line.add_data(Reference(s, min_col=3, min_row=mstart, max_row=m2), titles_from_data=True)
line.set_categories(Reference(s, min_col=2, min_row=m1, max_row=m2))
s.add_chart(line, "H36")

wb.save("excel/Online_Store_Summary.xlsx")
print("saved excel/Online_Store_Summary.xlsx")
