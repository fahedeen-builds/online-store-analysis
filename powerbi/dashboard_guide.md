# Power BI dashboard - how I built it

I could not export a .pbix from here, so this file explains the steps and the DAX I used. After you build the dashboard, save the .pbix in this folder and put screenshots in `/images`.

## 1. Connect the data

Option A (MySQL): Get Data > MySQL database > server `localhost`, database `online_store`, table `orders`.
Option B (no MySQL on the machine): Get Data > Text/CSV > `data/cleaned/orders_clean.csv`.

In Power Query, check that `Date` is Date type and `TotalPrice`, `NetRevenue` are Decimal. Then Close & Apply.

## 2. Date table

Modeling > New table:

```
Date = CALENDAR(MIN(orders[Date]), MAX(orders[Date]))
```

Mark it as a date table, then create a relationship `Date[Date]` -> `orders[Date]` (one to many).

## 3. Measures

```
Total Orders = COUNTROWS(orders)

Gross Sales = SUM(orders[TotalPrice])

Net Revenue = SUM(orders[NetRevenue])

Revenue Lost = [Gross Sales] - [Net Revenue]

Avg Order Value = DIVIDE([Net Revenue], SUM(orders[IsRevenue]))

Cancel Rate =
DIVIDE(CALCULATE(COUNTROWS(orders), orders[OrderStatus] = "Cancelled"), [Total Orders])

Return Rate =
DIVIDE(CALCULATE(COUNTROWS(orders), orders[OrderStatus] = "Returned"), [Total Orders])

Net Revenue Prev Month =
CALCULATE([Net Revenue], DATEADD('Date'[Date], -1, MONTH))

MoM Growth % =
DIVIDE([Net Revenue] - [Net Revenue Prev Month], [Net Revenue Prev Month])
```

## 4. Pages

Page 1 - Overview
- Cards: Net Revenue, Total Orders, Avg Order Value, Cancel Rate, Return Rate
- Line chart: Net Revenue by month (Date[Year-Month] on the axis)
- Donut: orders by OrderStatus
- Slicers: Year, Product, ReferralSource

Page 2 - Products and marketing
- Bar chart: Net Revenue by Product
- Clustered bar: Cancel Rate and Return Rate by Product
- Bar chart: Net Revenue by ReferralSource
- Table: CouponCode, Total Orders, Avg Order Value

Page 3 - Customers and payments
- Column chart: Net Revenue by PaymentMethod
- Matrix: PaymentMethod x OrderStatus (count of orders)
- Table: top 10 customers by Net Revenue (Top N filter)

## 5. Things to remember

- 2025 only has data up to June, so compare Jan-Jun across years or use the Year slicer.
- Keep colors consistent: one color for revenue, one (red) for cancelled/returned.
