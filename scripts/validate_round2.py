#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round 2 数据校验脚本（Python 标准库）。

校验：
  - data/competitive_matrix.csv（22 产品覆盖、外键、来源 ID）
  - data/product_capabilities.csv（22×6=132 行、能力状态枚举、置信度、来源 ID）
  - charts/ 三张图表存在性
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
CHARTS = os.path.join(HERE, "charts")

EVIDENCE_STATUS = {"verified_supported", "officially_claimed",
                   "third_party_reported", "not_public", "not_applicable"}
CONFIDENCE = {"high", "medium", "low"}
DIMENSIONS = {"复杂任务规划与执行", "工具调用与外部系统集成", "记忆与上下文管理",
              "多Agent协作", "权限、安全、审计与治理", "评测、监控与运行管理"}
CHARTS_NEEDED = ["player_landscape.png", "product_positioning.png", "competitive_matrix.png"]


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    results = []

    def add(level, msg):
        results.append((level, msg))

    companies = load("companies.csv")
    products = load("products.csv")
    sources = load("sources.csv")
    cm = load("competitive_matrix.csv")
    caps = load("product_capabilities.csv")

    company_ids = {c["company_id"] for c in companies}
    product_ids = {p["product_id"] for p in products}
    source_ids = {s["source_id"] for s in sources}

    # 1. 竞品矩阵：22 产品全覆盖
    cm_ids = [r["product_id"] for r in cm]
    add("PASS", f"competitive_matrix 记录数 = {len(cm)}")
    if len(cm_ids) != len(set(cm_ids)):
        add("FAIL", "competitive_matrix 产品 ID 重复")
    missing = product_ids - set(cm_ids)
    extra = set(cm_ids) - product_ids
    if missing:
        add("FAIL", f"competitive_matrix 未覆盖产品: {sorted(missing)}")
    else:
        add("PASS", f"competitive_matrix 覆盖全部 {len(product_ids)} 个产品")
    if extra:
        add("FAIL", f"competitive_matrix 存在无效 product_id: {sorted(extra)}")

    # 2. 竞品矩阵外键与来源
    for r in cm:
        if r["company_id"] not in company_ids:
            add("FAIL", f"{r['product_id']} company_id 无效: {r['company_id']}")
        for sid in r["source_ids"].split(","):
            sid = sid.strip()
            if sid and sid not in source_ids:
                add("FAIL", f"{r['product_id']} source_id 无效: {sid}")

    # 3. 能力矩阵：22×6=132
    add("PASS", f"product_capabilities 记录数 = {len(caps)}")
    key = set()
    for r in caps:
        key.add((r["product_id"], r["capability_dimension"]))
    if len(caps) != 22 * 6:
        add("FAIL", f"product_capabilities 应为 132 行，实际 {len(caps)}")
    expected = {(p, d) for p in product_ids for d in DIMENSIONS}
    missing_keys = expected - key
    extra_keys = key - expected
    if missing_keys:
        add("FAIL", f"能力矩阵缺失 {len(missing_keys)} 个组合")
    else:
        add("PASS", "能力矩阵 22×6 组合完整")
    if extra_keys:
        add("FAIL", f"能力矩阵多余组合: {sorted(extra_keys)}")

    # 4. 能力矩阵枚举与外键
    for r in caps:
        if r["product_id"] not in product_ids:
            add("FAIL", f"能力矩阵 product_id 无效: {r['product_id']}")
        if r["capability_dimension"] not in DIMENSIONS:
            add("FAIL", f"能力矩阵维度非法: {r['capability_dimension']}")
        if r["evidence_status"] not in EVIDENCE_STATUS:
            add("FAIL", f"{r['product_id']}/{r['capability_dimension']} 状态非法: {r['evidence_status']}")
        if r["confidence_level"] not in CONFIDENCE:
            add("FAIL", f"{r['product_id']}/{r['capability_dimension']} 置信度非法: {r['confidence_level']}")
        for sid in r["source_ids"].split(","):
            sid = sid.strip()
            if sid and sid not in source_ids:
                add("FAIL", f"能力矩阵 source_id 无效: {sid}")

    # 5. 图表存在性
    for c in CHARTS_NEEDED:
        p = os.path.join(CHARTS, c)
        if os.path.exists(p) and os.path.getsize(p) > 0:
            add("PASS", f"图表存在: charts/{c}")
        else:
            add("FAIL", f"图表缺失: charts/{c}")

    # 汇总
    n_fail = sum(1 for l, _ in results if l == "FAIL")
    n_pass = sum(1 for l, _ in results if l == "PASS")
    print("=" * 60)
    print("Round 2 数据校验报告")
    print("=" * 60)
    for lvl, msg in results:
        print(f"[{lvl:^5}] {msg}")
    print("-" * 60)
    print(f"汇总：PASS={n_pass}  FAIL={n_fail}")
    print("结论：" + ("FAIL —— 需修复" if n_fail else "PASS —— 全部通过"))
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
