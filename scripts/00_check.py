# -*- coding: utf-8 -*-
"""
模块 0：数据自检
确认 data/metrics.csv 完整、能被读、口径齐全。
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

df = pd.read_csv(DATA / "metrics.csv")

print("观测值行数：", len(df))
print("银行：", sorted(df["bank"].unique()))
print("指标：", sorted(df["metric"].unique()))
print("年份：", sorted(df["year"].unique().tolist()))
print("单位组合：")
print(df[["metric", "unit"]].drop_duplicates().to_string(index=False))
print("口径：", sorted(df["scope"].unique()))
print("来源数：", df["source"].nunique())

# 每组 (bank, metric) 应恰好 3 年
counts = df.groupby(["bank", "metric"])["year"].count()
bad = counts[counts != 3]
print("不完整序列：", "无" if len(bad) == 0 else bad.to_string())
