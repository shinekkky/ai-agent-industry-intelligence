#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从真实 CSV 生成 Round 3 五张商业化分析图。

  charts/pricing_model_comparison.png    定价模式分布
  charts/commercialization_landscape.png 客户案例行业分布(按证据质量)
  charts/cost_structure_scenarios.png    成本情景结构(illustrative_assumption)
  charts/market_opportunity_matrix.png   机会评分热力图(analytical_judgment)
  charts/agentops_competitive_landscape.png AgentOps 竞争图(公开标价)
"""

import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
CHARTS = os.path.join(HERE, "charts")

for name in ("Microsoft YaHei", "SimHei", "SimSun"):
    try:
        font_manager.findfont(name, fallback_to_default=False)
        plt.rcParams["font.family"] = name
        break
    except Exception:
        continue
plt.rcParams["axes.unicode_minus"] = False


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def note(ax, text):
    ax.annotate(text, xy=(0, -0.16), xycoords="axes fraction", fontsize=8, color="gray")


def chart_pricing():
    rows = load("pricing_database.csv")
    cnt = {}
    for r in rows:
        m = r["pricing_model"]
        cnt[m] = cnt.get(m, 0) + 1
    cnt = dict(sorted(cnt.items(), key=lambda kv: -kv[1]))
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(list(cnt.keys()), list(cnt.values()), color="#1565c0", edgecolor="black")
    for i, v in enumerate(cnt.values()):
        ax.text(i, v + 0.05, str(v), ha="center")
    ax.set_ylabel("产品数量", fontsize=10)
    ax.set_title("定价模式分布（22 个 Agent 产品）", fontsize=12)
    plt.xticks(rotation=20, ha="right", fontsize=9)
    note(ax, "数据来源：data/pricing_database.csv；产品数量≠市场份额；不同计价单位不可直接比价")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "pricing_model_comparison.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def chart_cases():
    rows = load("customer_cases.csv")
    # 按行业统计 + 证据质量
    industries = {}
    for r in rows:
        ind = r["industry"] or "未披露"
        ev = r["evidence_status"]
        industries.setdefault(ind, {"vendor_reported": 0, "customer_reported": 0, "total": 0})
        industries[ind]["total"] += 1
        if ev in ("vendor_reported", "customer_reported"):
            industries[ind][ev] += 1
    inds = sorted(industries, key=lambda k: -industries[k]["total"])
    fig, ax = plt.subplots(figsize=(9, 5))
    x = range(len(inds))
    ax.bar([i for i in x], [industries[k]["total"] for k in inds], color="#90caf9",
           edgecolor="black", label="案例总数")
    ax.bar([i for i in x], [industries[k]["customer_reported"] for k in inds],
           color="#2e7d32", edgecolor="black", label="客户自述")
    ax.set_xticks(list(x))
    ax.set_xticklabels(inds, fontsize=8)
    ax.set_ylabel("案例数", fontsize=10)
    ax.set_title("商业化客户案例：行业分布与证据质量", fontsize=12)
    ax.legend(fontsize=8)
    note(ax, "数据来源：data/customer_cases.csv；案例数≠客户市场份额；绝大多数为 vendor_reported")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "commercialization_landscape.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def chart_cost():
    rows = load("cost_assumptions.csv")
    names, infer, infra, human, deploy, other = [], [], [], [], [], []
    for r in rows:
        tasks = float(r["monthly_tasks"])
        calls = float(r["avg_model_calls_per_task"])
        in_t = float(r["avg_input_tokens"]); out_t = float(r["avg_output_tokens"])
        in_p = float(r["input_price_per_million"]) / 1e6; out_p = float(r["output_price_per_million"]) / 1e6
        inference = tasks * calls * in_t * in_p + tasks * calls * out_t * out_p
        names.append(r["scenario_name"].split("(")[0])
        infer.append(inference)
        infra.append(float(r["infrastructure_cost"]))
        human.append(float(r["human_review_cost"]))
        deploy.append(float(r["deployment_cost"]))
        other.append(float(r["other_cost"]))
    fig, ax = plt.subplots(figsize=(9, 5))
    b1 = ax.bar(names, infer, label="推理成本", color="#1565c0")
    b2 = ax.bar(names, infra, bottom=infer, label="基础设施", color="#42a5f5")
    bot = [i + j for i, j in zip(infer, infra)]
    b3 = ax.bar(names, human, bottom=bot, label="人工审核", color="#ef6c00")
    bot = [i + j for i, j in zip(bot, human)]
    b4 = ax.bar(names, deploy, bottom=bot, label="部署", color="#7b1fa2")
    bot = [i + j for i, j in zip(bot, deploy)]
    ax.bar(names, other, bottom=bot, label="其他", color="#bdbdbd")
    ax.set_ylabel("月度成本（USD）", fontsize=10)
    ax.set_title("成本情景结构对比（illustrative_assumption）", fontsize=12)
    ax.legend(fontsize=8)
    note(ax, "数据来源：data/cost_assumptions.csv + scripts/model_cost_scenarios.py；为演示假设，非真实经营数据")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "cost_structure_scenarios.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def chart_opportunity():
    # analytical_judgment 评分（来自 analysis/market-opportunities.md 附录）
    dims = ["痛点", "付费意愿", "频率", "ROI可量化", "技术可行", "集成难度↓", "监管风险↓", "竞争强度↓", "商业证据"]
    scenarios = {
        "客服Agent": [5, 5, 5, 5, 4, 3, 3, 4, 5],
        "企业工作流自动化": [4, 4, 4, 4, 3, 4, 3, 3, 3],
        "Agent安全治理": [4, 5, 3, 3, 3, 3, 5, 2, 2],
        "企业知识管理": [3, 4, 4, 2, 4, 3, 4, 4, 3],
        "Agent评测监控": [4, 3, 4, 3, 3, 2, 3, 2, 2],
        "软件开发Agent": [3, 4, 5, 3, 4, 2, 2, 4, 2],
        "数据分析Agent": [3, 3, 3, 3, 4, 3, 3, 3, 2],
        "数据连接与权限": [3, 4, 4, 2, 4, 3, 4, 3, 2],
        "销售Agent": [3, 4, 3, 2, 3, 3, 2, 4, 2],
        "金融专业Agent": [4, 3, 3, 3, 3, 4, 5, 3, 2],
        "工业物流Agent": [3, 3, 3, 3, 2, 5, 3, 2, 2],
    }
    keys = list(scenarios.keys())
    mat = [scenarios[k] for k in keys]
    fig, ax = plt.subplots(figsize=(11, 7))
    im = ax.imshow(mat, cmap="YlOrRd", vmin=1, vmax=5, aspect="auto")
    ax.set_xticks(range(len(dims)))
    ax.set_xticklabels(dims, fontsize=8, rotation=30, ha="right")
    ax.set_yticks(range(len(keys)))
    ax.set_yticklabels(keys, fontsize=8)
    for i in range(len(keys)):
        for j in range(len(dims)):
            ax.text(j, i, str(mat[i][j]), ha="center", va="center", fontsize=8)
    ax.set_title("商业化机会评分热力图（analytical_judgment，1–5 分）", fontsize=12)
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02, label="评分")
    note(ax, "评分来源：analysis/market-opportunities.md 附录；为分析判断非客观统计；↓表示分数越高越不利")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "market_opportunity_matrix.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def chart_agentops():
    rows = load("agentops_products.csv")
    labels, prices, colors = [], [], []
    for r in rows:
        labels.append(r["tool_name"])
        lp = r["list_price"]
        if lp in ("not_public", "0"):
            prices.append(0)
        else:
            try:
                prices.append(float(lp))
            except ValueError:
                prices.append(0)
        colors.append("#1565c0" if r["agent_specific"] == "是" else "#9e9e9e")
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(labels, prices, color=colors, edgecolor="black")
    for b, r in zip(bars, rows):
        if r["list_price"] == "not_public":
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1, "未公开", ha="center", fontsize=7)
        elif r["list_price"] == "0":
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1, "开源免费", ha="center", fontsize=7)
    ax.set_ylabel("公开标价（USD/月，仅可比计价单位）", fontsize=9)
    ax.set_title("AgentOps 竞争图：公开标价与 Agent 专属度", fontsize=12)
    ax.set_xticklabels(labels, rotation=25, ha="right", fontsize=8)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color="#1565c0", label="Agent 专属"),
                       Patch(color="#9e9e9e", label="相邻/通用")], fontsize=8)
    note(ax, "数据来源：data/agentops_products.csv；仅展示公开标价；未公开/免费不计入金额比较；标价≠市场份额")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "agentops_competitive_landscape.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(CHARTS, exist_ok=True)
    chart_pricing()
    chart_cases()
    chart_cost()
    chart_opportunity()
    chart_agentops()
    print("已生成 5 张 Round 3 图表")


if __name__ == "__main__":
    main()
