# -*- coding: utf-8 -*-
"""
模块 2 + 模块 3：读年报指标表 → 口径校验 → 算同比 / 百分点变化 → 写结果表
"""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GEN = ROOT / "generated"

# 指标代码 -> 中文名
METRICS = {
    "revenue": "营业收入",
    "net_profit": "归母净利润",
    "npl_ratio": "不良贷款率",
    "provision_coverage": "拨备覆盖率",
}

# 指标代码 -> 必须配的单位
UNITS = {
    "revenue": "亿元",
    "net_profit": "亿元",
    "npl_ratio": "%",
    "provision_coverage": "%",
}

# 比率类指标：变化=百分点（本期 - 上期）；金额类：变化=同比 %
RATIO_METRICS = ["npl_ratio", "provision_coverage"]

BANKS = ["招商银行", "平安银行"]
YEARS = [2023, 2024, 2025]

df = pd.read_csv(DATA / "metrics.csv")
print("读入观测值：", len(df))

# 1.口径校验

problems = []
# 1) 行数
if len(df) != 24:
    problems.append(f"行数不对：应为 24 行，实际 {len(df)} 行")

# 2) 重复
n_dup = df.duplicated(subset=["bank", "metric", "year"]).sum()
if n_dup > 0:
    problems.append(f"重复记录：{n_dup} 行（同一银行、指标、年份出现多次）")

# 3~7) 逐行检查：银行、指标、年份、单位、口径、数值范围
for bank, metric, year, value, unit, scope in zip(
        df["bank"], df["metric"], df["year"], df["value"], df["unit"], df["scope"]):
    where = f"{bank} {metric} {year}"
    if bank not in BANKS:
        problems.append(f"银行不认识：{where}")
    if metric not in METRICS:
        problems.append(f"指标不认识：{where}")
    if year not in YEARS:
        problems.append(f"年份不在范围：{where}")
    if metric in UNITS and unit != UNITS[metric]:
        problems.append(f"单位不对：{where} 应为 {UNITS[metric]}，实际 {unit}")
    if scope != "group":
        problems.append(f"口径不是集团口径：{where} scope={scope}（本行等其他口径不能混用）")
    if metric in RATIO_METRICS:
        if not (0 < value < 1000):
            problems.append(f"数值越界：{where} = {value}（比率应在 0~1000 之间）")
    elif value <= 0:
        problems.append(f"数值越界：{where} = {value}（金额应 > 0）")

# 8) 缺失
for bank in BANKS:
    for metric in METRICS:
        sub = df[(df["bank"] == bank) & (df["metric"] == metric)]
        if len(sub) == 0:
            problems.append(f"缺失记录：{bank} {metric} 一行都没有")
        elif len(sub) != 3:
            problems.append(f"年份不齐：{bank} {metric} 只有 {len(sub)} 行（应为 3 年）")

if problems:
    print("口径校验未通过：")
    for p in problems:
        print("  -", p)
else:
    print("口径校验：通过")

# 2.变化

changes = []
for metric in METRICS:
    for bank in BANKS:
        sub = df[(df["bank"] == bank) & (df["metric"] == metric)]
        sub = sub.sort_values("year").reset_index(drop=True)
        for i in range(1, len(sub)):
            cur_value = sub["value"][i]
            prev_value = sub["value"][i - 1]
            if metric in RATIO_METRICS:
                change = cur_value - prev_value
                unit = "pp"
            else:
                change = (cur_value - prev_value) / prev_value * 100
                unit = "%"
            changes.append({
                "metric": metric,
                "指标": METRICS[metric],
                "bank": bank,
                "year": int(sub["year"][i]),
                "prev_year": int(sub["year"][i - 1]),
                "value": round(cur_value, 2),
                "prev_value": round(prev_value, 2),
                "change": round(change, 2),
                "change_unit": unit,
            })

changes_df = pd.DataFrame(changes)

# 3.写 CSV
GEN.mkdir(exist_ok=True)
changes_df.to_csv(GEN / "03_同比与百分点.csv", index=False, encoding="utf-8")
print("已写入：", GEN / "03_同比与百分点.csv", f"（{len(changes_df)} 行）")
print("变化条数：", len(changes_df))
print(changes_df.to_string(index=False))
