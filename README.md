# Online Store Orders Analysis

Data analysis project on an online store's order data (1,200 orders, Jan 2023 to Jun 2025). I cleaned the data in Python, stored it in MySQL, wrote the analysis queries in SQL, summarised it in Excel and built a dashboard in Power BI.

## Tools

- Python (pandas, matplotlib, seaborn, SQLAlchemy)
- MySQL
- Excel (SUMIFS / COUNTIFS summary with charts)
- Power BI (DAX measures, 3 page dashboard)

## The data

One table, 14 columns: OrderID, Date, CustomerID, Product, Quantity, UnitPrice, ShippingAddress, PaymentMethod, OrderStatus, TrackingNumber, ItemsInCart, CouponCode, ReferralSource, TotalPrice.

Checks I ran: no duplicate OrderIDs or tracking numbers, TotalPrice always equals Quantity x UnitPrice, and the only missing values were in CouponCode (309 rows, which just means no coupon was used). I filled those with "No Coupon".

I added a few columns: Year, Month, YearMonth, Quarter, `IsRevenue` (0 if the order was Cancelled or Returned) and `NetRevenue` (TotalPrice x IsRevenue). Pending orders are still counted as revenue, which is an assumption you can change in the cleaning script.

## Project structure

```
data/raw/        original Excel file
data/cleaned/    cleaned CSV
python/          01_clean_and_eda.py, 02_load_to_mysql.py, 03_build_excel_summary.py
sql/             01_create_table.sql, 02_analysis_queries.sql
excel/           Online_Store_Summary.xlsx
powerbi/         dashboard_guide.md (+ your .pbix)
images/          charts
```

## How to run it

```
pip install -r requirements.txt
python python/01_clean_and_eda.py
```

Then run `sql/01_create_table.sql` in MySQL Workbench, set your password in `python/02_load_to_mysql.py` (or use the DB_USER / DB_PASSWORD environment variables) and run:

```
python python/02_load_to_mysql.py
python python/03_build_excel_summary.py
```

After that run the queries in `sql/02_analysis_queries.sql` one by one.

## What I found

- Gross order value is about 1.26M but net revenue is only about 745K. Roughly 20.8% of orders were cancelled and 20.6% were returned, so about 41% of the order value never turned into revenue. This is the biggest problem in the data.
- Printer (121K) and Chair (120.3K) bring the most net revenue, Phone is the lowest (94.5K). The gap between products is not big, so I would not read too much into the ranking.
- Chair has the highest cancellation rate (25.3%). Tablet has the highest return rate (24%).
- Instagram is the best referral source by net revenue (175.5K) and also has the best success rate (62.9% of its orders were not cancelled or returned). Referral is the weakest.
- Coupons make almost no difference to average order value (all between about 1,036 and 1,070). Orders with no coupon actually have the lowest cancel rate (18.8%).
- Online payments have the lowest return rate (14.7%) compared to 21 to 23% for the other methods.
- Thursday is the strongest day for net revenue and Saturday the weakest.
- Only 11 of 1,189 customers ordered more than once, so repeat purchase is very low. Because of this, my RFM segmentation is mostly driven by spend and recency, not frequency.
- Jan to Jun net revenue went from about 160K (2023) to 157K (2024) to 114K (2025), so 2025 is noticeably lower.

## Limitations

- The dataset looks quite evenly spread (similar order counts per product, source, status), so differences between groups are small and I would not call them statistically solid.
- The data has no cost or margin column, so I can only talk about revenue, not profit.
- Coupon codes are recorded but TotalPrice has no discount applied, so I could not measure the real discount impact.

## Screenshots

Add your Power BI dashboard screenshots here after you build it.

![Monthly revenue](images/monthly_revenue.png)
![Revenue by product](images/revenue_by_product.png)
