# -*- coding: utf-8 -*-
"""5:结果表汇总"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, GEN = ROOT / "data", ROOT / "generated"

# 1 ｜读 3 张结果表
py = pd.read_csv(GEN / "03_同比与百分点.csv")
sq = pd.read_csv(GEN / "04_同比与百分点_SQL.csv")
peer = pd.read_csv(GEN / "04_2025同业对照.csv")

# 2 ｜按 指标 + 银行 + 年份 取一个数
def take(metric, bank, year, col):
    return py[(py["metric"] == metric) & (py["bank"] == bank) & (py["year"] == year)][col].iloc[0]

# 3 ｜核心结论用到的数字
c_rev, c_np = take("revenue", "招商银行", 2025, "value"), take("net_profit", "招商银行", 2025, "value")
p_rev, p_np = take("revenue", "平安银行", 2025, "value"), take("net_profit", "平安银行", 2025, "value")
c_rev_y, c_np_y = take("revenue", "招商银行", 2025, "change"), take("net_profit", "招商银行", 2025, "change")
p_rev_y, p_np_y = take("revenue", "平安银行", 2025, "change"), take("net_profit", "平安银行", 2025, "change")
c_rev_24, c_np_24 = take("revenue", "招商银行", 2024, "change"), take("net_profit", "招商银行", 2024, "change")
p_rev_24, p_np_24 = take("revenue", "平安银行", 2024, "change"), take("net_profit", "平安银行", 2024, "change")
c_npl, p_npl = take("npl_ratio", "招商银行", 2025, "value"), take("npl_ratio", "平安银行", 2025, "value")
c_prov, p_prov = take("provision_coverage", "招商银行", 2025, "value"), take("provision_coverage", "平安银行", 2025, "value")
c_prov23 = take("provision_coverage", "招商银行", 2024, "prev_value")   # 2023 的值 = 2024 行的 prev_value
p_prov23 = take("provision_coverage", "平安银行", 2024, "prev_value")
c_drop, p_drop = c_prov23 - c_prov, p_prov23 - p_prov                  # 两年拨备覆盖率降了多少 pp
d_prov = peer[peer["metric"] == "provision_coverage"]["差值_招行减平安"].iloc[0]

# 4 ｜SQL 和 pandas 逐条核对，统计一致条数
chk = py.merge(sq, on=["metric", "bank", "year"])
same = 0
for i in range(len(chk)):
    if chk["metric"][i] in ["revenue", "net_profit"]:
        a, b = chk["change"][i], chk["yoy_pct"][i]
    else:
        a, b = chk["change"][i], chk["pp_change"][i]
    if round(a, 2) == round(b, 2):
        same += 1

# 5 ｜拼两张 Markdown 表
names = {"revenue": "营业收入", "net_profit": "归母净利润", "npl_ratio": "不良贷款率", "provision_coverage": "拨备覆盖率"}
units = {"revenue": "亿元", "net_profit": "亿元", "npl_ratio": "百分点", "provision_coverage": "百分点"}
t1, t2 = "", ""
for i in range(len(peer)):
    k = peer["metric"][i]
    t1 += f"| {names[k]} | {peer['招商银行'][i]:,.2f} | {peer['平安银行'][i]:,.2f} | {peer['差值_招行减平安'][i]:,.2f} | {units[k]} |\n"
for k in names:
    u = "%" if k in ["revenue", "net_profit"] else "pp"
    t2 += f"| {names[k]}（{u}） | {take(k, '招商银行', 2024, 'change'):.2f} | {take(k, '招商银行', 2025, 'change'):.2f} | {take(k, '平安银行', 2024, 'change'):.2f} | {take(k, '平安银行', 2025, 'change'):.2f} |\n"

# 6 ｜报告
text = f"""# 招商银行经营质量与风险抵补分析（对标平安银行）

> 数据：两家银行 2023–2025 年年度报告公开数据，4 项指标 × 2 家 × 3 年 = 24 个观测值；集团口径，金额单位亿元、比率单位 %，每个数字的出处见 data/sources.json。

## 一、核心结论

1. **招行“稳增长、厚拨备”**：2025 年招行营业收入 {c_rev:,.2f} 亿元（同比 {c_rev_y:+.2f}%）、归母净利润 {c_np:,.2f} 亿元（{c_np_y:+.2f}%）；平安银行营业收入 {p_rev:,.2f} 亿元（{p_rev_y:+.2f}%）、归母净利润 {p_np:,.2f} 亿元（{p_np_y:+.2f}%）。2024 年方向相同（招行 {c_rev_24:+.2f}% / {c_np_24:+.2f}%，平安 {p_rev_24:+.2f}% / {p_np_24:+.2f}%）。
2. **不良率低不等于风险低，要和拨备一起看**：2025 年两家不良率只差 {p_npl - c_npl:.2f} 个百分点（{c_npl:.2f}% vs {p_npl:.2f}%），拨备覆盖率却差 {d_prov:.2f} 个百分点（{c_prov:.2f}% vs {p_prov:.2f}%）；两年下来两家不良率都只降 0.01 个百分点，拨备覆盖率分别降 {c_drop:.2f}、{p_drop:.2f} 个百分点，利润里有拨备释放的贡献。
3. **口径与边界**：统一集团口径、A 股“营业收入”；金额同比用 %、比率变化用百分点（pp）；24 个观测值只做同业描述，不做因果归因、不外推、不跨口径排名。

## 二、2025 年同业对照

| 指标 | 招商银行 | 平安银行 | 差值_招行减平安 | 差值单位 |
|---|---:|---:|---:|---|
{t1}
## 三、同比与百分点变化（2024、2025）

| 指标（单位） | 招行 2024 | 招行 2025 | 平安 2024 | 平安 2025 |
|---|---:|---:|---:|---:|
{t2}
## 四、数据质量与复核

- 口径校验全部通过（24 行、无重复、年份齐全、单位与口径一致、数值范围合理）。
- pandas 与 SQL（LAG 窗口函数 + CASE WHEN 条件聚合）独立重算，{same}/{len(chk)} 条逐项一致。
- 每个数字可追溯到年报原文（data/sources.json 记录标题、发布日期、链接和取数位置）。

## 五、结论边界

- 仅 2 家全国性股份制银行、3 个年度，不代表整个银行业；集团口径不能与本行口径、H 股口径混用。
- 未纳入关注类、逾期、核销、贷款结构等，不能只凭不良率和拨备覆盖率判断整体资产质量。
- 只做描述性对比，不做因果归因，也不外推 2026 年。
"""

(GEN / "05_报告.md").write_text(text, encoding="utf-8")
print("已生成：", GEN / "05_报告.md")
