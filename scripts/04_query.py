# -*- coding: utf-8 -*-
"""
模块 4
"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SQL = ROOT / "sql"
GEN = ROOT / "generated"

# 1) 建内存数据库、把 24 行 CSV 变成 metrics 表
conn = sqlite3.connect(":memory:")
df = pd.read_csv(DATA / "metrics.csv")
df.to_sql("metrics", conn, index=False)
GEN.mkdir(exist_ok=True)

# 2) 逐个 sql 文件执行，
jobs = [
    ("year_over_year.sql", "04_同比与百分点_SQL.csv"),
    ("peer_compare_2025.sql", "04_2025同业对照.csv"),
]
for sql_name, out_name in jobs:
    sql = (SQL / sql_name).read_text(encoding="utf-8")
    result = pd.read_sql(sql, conn)
    print("\n==", sql_name, "行数：", len(result))
    print(result.to_string(index=False))
    result.to_csv(GEN / out_name, index=False, encoding="utf-8")
    print("已写入：", GEN / out_name)

conn.close()
