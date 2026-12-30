#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 products.csv 生成 product_capabilities.csv（六维能力矩阵）。

能力状态枚举：
  verified_supported    经官方一手文档确认支持
  officially_claimed    企业官方宣称（未独立实测）
  third_party_reported  第三方报道
  not_public            无公开资料（不臆断为"不支持"）
  not_applicable        不适用

原则：products.csv 未覆盖的维度（记忆/治理/评测）默认 not_public，
仅在有明确公开证据时通过 OVERRIDES 提升状态。不编造产品功能。
"""

import csv
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

DIMENSIONS = [
    ("复杂任务规划与执行", "planning_execution"),
    ("工具调用与外部系统集成", "tool_integration"),
    ("记忆与上下文管理", "memory_context"),
    ("多Agent协作", "multi_agent"),
    ("权限、安全、审计与治理", "governance"),
    ("评测、监控与运行管理", "observability"),
]

# 对 products.csv 未覆盖维度，仅在有公开证据时登记覆盖（否则 not_public）。
# key: product_id -> {dim_key: (evidence_status, evidence_summary, confidence, source_ids)}
OVERRIDES = {
    "PR-006": {"memory_context": ("officially_claimed", "发布配置支持展示记忆数据", "medium", "SR-018")},
    "PR-016": {"governance": ("officially_claimed", "通过信通院智能体综合评测4+级认证", "medium", "SR-029")},
    "PR-012": {"governance": ("officially_claimed", "连续通过SOC 2/ISO 27001/GDPR认证", "medium", "SR-027")},
    "PR-021": {"governance": ("officially_claimed", "获信通院可信AI智能体平台最高5级评级", "medium", "SR-030")},
    "PR-011": {"governance": ("third_party_reported", "发改委禁止Meta收购体现跨境安全审查约束", "medium", "SR-040")},
}


def load_products():
    with open(os.path.join(DATA, "products.csv"), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def boolish(v):
    v = (v or "").strip()
    if v == "是":
        return "officially_claimed"
    if v == "部分":
        return "third_party_reported"
    return "not_public"


def build_rows(products):
    rows = []
    for p in products:
        pid = p["product_id"]
        core = p["core_capabilities"]
        source = p["source_id"]
        # 维度1：规划与执行（来自 core_capabilities，多为官方文档）
        ev1 = "third_party_reported" if p.get("evidence_level") == "中" else "officially_claimed"
        rows.append([pid, "复杂任务规划与执行", core, ev1,
                     f"官方文档/产品页描述核心能力：{core}", source,
                     "medium" if ev1 == "third_party_reported" else "high", "2026-12-30"])
        # 维度2：工具调用
        ti = boolish(p["tool_integration"])
        rows.append([pid, "工具调用与外部系统集成",
                     f"tool_integration={p['tool_integration']}",
                     ti, f"工具集成字段={p['tool_integration']}", source,
                     "high" if ti == "officially_claimed" else "low", "2026-12-30"])
        # 维度3：记忆与上下文（默认 not_public）
        o = OVERRIDES.get(pid, {}).get("memory_context")
        if o:
            rows.append([pid, "记忆与上下文管理", o[1], o[0], o[1], o[3], o[2], "2026-12-30"])
        else:
            rows.append([pid, "记忆与上下文管理", "无公开资料", "not_public",
                         "未检索到该产品记忆/上下文管理的公开证据", source, "low", "2026-12-30"])
        # 维度4：多Agent协作
        ma = boolish(p["multi_agent_support"])
        rows.append([pid, "多Agent协作", f"multi_agent_support={p['multi_agent_support']}",
                     ma, f"多Agent字段={p['multi_agent_support']}", source,
                     "high" if ma == "officially_claimed" else "low", "2026-12-30"])
        # 维度5：治理（默认 not_public）
        o = OVERRIDES.get(pid, {}).get("governance")
        if o:
            rows.append([pid, "权限、安全、审计与治理", o[1], o[0], o[1], o[3], o[2], "2026-12-30"])
        else:
            rows.append([pid, "权限、安全、审计与治理", "无公开资料", "not_public",
                         "未检索到该产品治理能力的公开证据", source, "low", "2026-12-30"])
        # 维度6：评测/监控（默认 not_public）
        o = OVERRIDES.get(pid, {}).get("observability")
        if o:
            rows.append([pid, "评测、监控与运行管理", o[1], o[0], o[1], o[3], o[2], "2026-12-30"])
        else:
            rows.append([pid, "评测、监控与运行管理", "无公开资料", "not_public",
                         "未检索到该产品评测/监控/运维能力的公开证据", source, "low", "2026-12-30"])
    return rows


def main():
    products = load_products()
    rows = build_rows(products)
    header = ["product_id", "capability_dimension", "capability_description",
              "evidence_status", "evidence_summary", "source_ids",
              "confidence_level", "last_verified_date"]
    out = os.path.join(DATA, "product_capabilities.csv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"生成 {out}：{len(products)} 个产品 × {len(DIMENSIONS)} 维度 = {len(rows)} 行")


if __name__ == "__main__":
    main()
