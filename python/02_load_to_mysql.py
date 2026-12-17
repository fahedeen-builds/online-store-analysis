"""
Step 2: push the cleaned CSV into MySQL.

Change the connection details below (or set them as environment variables)
before running:
    python python/02_load_to_mysql.py
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text

USER = os.getenv("DB_USER", "root")
PASSWORD = os.getenv("DB_PASSWORD", "your_password")
HOST = os.getenv("DB_HOST", "localhost")
DB = os.getenv("DB_NAME", "online_store")

engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}/{DB}")

df = pd.read_csv("data/cleaned/orders_clean.csv", parse_dates=["Date"])

# the table itself is created by sql/01_create_table.sql, so we only append
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE orders"))
df.to_sql("orders", engine, if_exists="append", index=False, chunksize=500)

with engine.connect() as conn:
    n = conn.execute(text("SELECT COUNT(*) FROM orders")).scalar()
print("Rows in orders table:", n)
