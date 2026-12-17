"""
Step 1: load the raw Excel file, check quality, clean it and
save a cleaned CSV + a few charts.

Run from the project root:
    python python/01_clean_and_eda.py
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

RAW = "data/raw/Online-Store-Orders.xlsx"
OUT = "data/cleaned/orders_clean.csv"

df = pd.read_excel(RAW)
print("Shape:", df.shape)

# ---------- quality checks ----------
print("\nNulls per column:")
print(df.isna().sum()[df.isna().sum() > 0])

print("\nDuplicate OrderIDs:", df["OrderID"].duplicated().sum())
print("Duplicate TrackingNumbers:", df["TrackingNumber"].duplicated().sum())

calc = df["Quantity"] * df["UnitPrice"]
# small tolerance because of float rounding
print("Rows where TotalPrice != Quantity*UnitPrice:", ((calc - df["TotalPrice"]).abs() > 0.01).sum())

# ---------- cleaning ----------
df["CouponCode"] = df["CouponCode"].fillna("No Coupon")
df["Date"] = pd.to_datetime(df["Date"])

for col in ["Product", "PaymentMethod", "OrderStatus", "ReferralSource", "CouponCode"]:
    df[col] = df[col].str.strip()

# helper columns used later in SQL / Power BI
df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month
df["YearMonth"] = df["Date"].dt.to_period("M").astype(str)
df["Quarter"] = df["Date"].dt.quarter

# an order only counts as real revenue if it was not cancelled or returned
df["IsRevenue"] = (~df["OrderStatus"].isin(["Cancelled", "Returned"])).astype(int)
df["NetRevenue"] = df["TotalPrice"] * df["IsRevenue"]

df.to_csv(OUT, index=False)
print(f"\nSaved {OUT}  ({len(df)} rows)")

# ---------- quick EDA ----------
sns.set_theme(style="whitegrid")

# 1. monthly revenue (net)
monthly = df.groupby("YearMonth")["NetRevenue"].sum()
plt.figure(figsize=(11, 4))
monthly.plot(marker="o")
plt.title("Monthly net revenue")
plt.xlabel("")
plt.ylabel("Revenue")
plt.xticks(rotation=60)
plt.tight_layout()
plt.savefig("images/monthly_revenue.png", dpi=130)
plt.close()

# 2. revenue by product
prod = df.groupby("Product")["NetRevenue"].sum().sort_values()
plt.figure(figsize=(7, 4))
prod.plot(kind="barh", color="#3b6ea5")
plt.title("Net revenue by product")
plt.tight_layout()
plt.savefig("images/revenue_by_product.png", dpi=130)
plt.close()

# 3. order status split
status = df["OrderStatus"].value_counts()
plt.figure(figsize=(6, 4))
status.plot(kind="bar", color="#c0504d")
plt.title("Orders by status")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("images/order_status.png", dpi=130)
plt.close()

# 4. revenue by referral source
ref = df.groupby("ReferralSource")["NetRevenue"].sum().sort_values()
plt.figure(figsize=(7, 4))
ref.plot(kind="barh", color="#4f9a6b")
plt.title("Net revenue by referral source")
plt.tight_layout()
plt.savefig("images/revenue_by_referral.png", dpi=130)
plt.close()

print("Charts saved in images/")
