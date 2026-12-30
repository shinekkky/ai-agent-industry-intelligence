#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从真实 CSV 生成三张行业分析图（支持中文，标注来源与口径）。

  charts/player_landscape.png    玩家地图（四类厂商的企业/产品数量）
  charts/product_positioning.png 产品定位分布（按产品类型）
  charts/competitive_matrix.png  能力矩阵热力图（产品 × 六维度 × 证据状态）

原则：使用真实 CSV 数据；未知不补；产品数量不等于市场份额（图上注明）。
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

# 中文字体
for name in ("Microsoft YaHei", "SimHei", "SimSun"):
    try:
        font_manager.findfont(name, fallback_to_default=False)
        plt.rcParams["font.family"] = name
        break
    except Exception:
        continue
plt.rcParams["axes.unicode_minus"] = False

CATEGORY_MAP = {
    "综合科技与云平台厂商": "综合科技与云平台厂商",
    "大模型原生企业": "模型原生厂商",
    "SaaS与企业软件厂商": "企业软件与SaaS厂商",
    "AI专业厂商": "垂直Agent与专业平台厂商",
    "Agent创业公司": "垂直Agent与专业平台厂商",
}
CAT_ORDER = ["综合科技与云平台厂商", "模型原生厂商", "企业软件与SaaS厂商", "垂直Agent与专业平台厂商"]
CAT_COLOR = {
    "综合科技与云平台厂商": "#1565c0",
    "模型原生厂商": "#7b1fa2",
    "企业软件与SaaS厂商": "#2e7d32",
    "垂直Agent与专业平台厂商": "#ef6c00",
}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def footnote(ax, text):
    ax.annotate(text, xy=(0, -0.14), xycoords="axes fraction", fontsize=8, color="gray")


def chart_landscape():
    companies = load("companies.csv")
    products = load("products.csv")
    prod_by_co = {}
    for p in products:
        prod_by_co[p["company_id"]] = prod_by_co.get(p["company_id"], 0) + 1

    comp_by_cat = {}
    prod_by_cat = {}
    for c in companies:
        cat = CATEGORY_MAP.get(c["company_type"], "其他")
        comp_by_cat[cat] = comp_by_cat.get(cat, 0) + 1
        prod_by_cat[cat] = prod_by_cat.get(cat, 0) + prod_by_co.get(c["company_id"], 0)

    cats = [c for c in CAT_ORDER if c in comp_by_cat]
    x = range(len(cats))
    fig, ax = plt.subplots(figsize=(9, 5))
    w = 0.38
    ax.bar([i - w / 2 for i in x], [comp_by_cat[c] for c in cats], w,
           label="企业数量", color="#90caf9", edgecolor="black")
    ax.bar([i + w / 2 for i in x], [prod_by_cat[c] for c in cats], w,
           label="产品数量", color="#1565c0", edgecolor="black")
    ax.set_xticks(list(x))
    ax.set_xticklabels(cats, fontsize=9)
    ax.set_ylabel("数量", fontsize=10)
    ax.set_title("中国 AI Agent 玩家地图：四类厂商的企业与产品数量", fontsize=12)
    ax.legend()
    for i, c in enumerate(cats):
        ax.text(i - w / 2, comp_by_cat[c] + 0.1, str(comp_by_cat[c]), ha="center", fontsize=9)
        ax.text(i + w / 2, prod_by_cat[c] + 0.1, str(prod_by_cat[c]), ha="center", fontsize=9)
    footnote(ax, "数据来源：data/companies.csv、data/products.csv（2026-12-30）；数量≠市场份额")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "player_landscape.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def chart_positioning():
    cm = load("competitive_matrix.csv")
    types = {}
    for r in cm:
        t = r["product_type"]
        types[t] = types.get(t, 0) + 1
    types = dict(sorted(types.items(), key=lambda kv: -kv[1]))
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = plt.cm.viridis([i / max(len(types), 1) for i in range(len(types))])
    bars = ax.barh(list(types.keys()), list(types.values()), color=colors, edgecolor="black")
    for b, v in zip(bars, types.values()):
        ax.text(b.get_width() + 0.05, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9)
    ax.set_xlabel("产品数量", fontsize=10)
    ax.set_title("产品定位分布：按产品类型（N=22）", fontsize=12)
    ax.invert_yaxis()
    footnote(ax, "数据来源：data/competitive_matrix.csv（2026-12-30）；产品数量≠市场份额")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "product_positioning.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def chart_matrix():
    caps = load("product_capabilities.csv")
    prods = load("products.csv")
    name = {p["product_id"]: p["product_name"] for p in prods}
    dims = ["复杂任务规划与执行", "工具调用与外部系统集成", "记忆与上下文管理",
            "多Agent协作", "权限、安全、审计与治理", "评测、监控与运行管理"]
    status_val = {
        "verified_supported": 4, "officially_claimed": 3,
        "third_party_reported": 2, "not_public": 1, "not_applicable": 0,
    }
    pids = sorted({c["product_id"] for c in caps},
                  key=lambda pid: int(pid.split("-")[1]))
    grid = {}
    for c in caps:
        grid[(c["product_id"], c["capability_dimension"])] = c["evidence_status"]

    mat = [[status_val.get(grid.get((pid, d), "not_public"), 1) for d in dims] for pid in pids]

    fig, ax = plt.subplots(figsize=(11, 9))
    cmap = matplotlib.colors.ListedColormap(["#eeeeee", "#bdbdbd", "#ef6c00", "#1565c0", "#2e7d32"])
    bounds = [-0.5, 0.5, 1.5, 2.5, 3.5, 4.5]
    norm = matplotlib.colors.BoundaryNorm(bounds, cmap.N)
    im = ax.imshow(mat, cmap=cmap, norm=norm, aspect="auto")
    ax.set_xticks(range(len(dims)))
    ax.set_xticklabels(dims, fontsize=9, rotation=30, ha="right")
    ax.set_yticks(range(len(pids)))
    ax.set_yticklabels([f"{pid} {name.get(pid, '')}" for pid in pids], fontsize=7)
    ax.set_title("产品能力矩阵：六维度 × 22 产品（证据状态）", fontsize=12)
    labels = ["不适用", "无公开资料", "第三方报道", "官方宣称", "官方文档确认"]
    cbar = fig.colorbar(im, ax=ax, ticks=[0, 1, 2, 3, 4], fraction=0.025, pad=0.02)
    cbar.ax.set_yticklabels(labels, fontsize=8)
    footnote(ax, "数据来源：data/product_capabilities.csv（2026-12-30）；not_public 表示无公开资料，不表示不支持")
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "competitive_matrix.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(CHARTS, exist_ok=True)
    chart_landscape()
    chart_positioning()
    chart_matrix()
    print("已生成：player_landscape.png / product_positioning.png / competitive_matrix.png")


if __name__ == "__main__":
    main()
