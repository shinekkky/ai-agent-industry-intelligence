#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round 3 数据校验脚本。

校验 5 张新增表：customer_cases / pricing_database / business_models /
cost_assumptions / agentops_products。检查主键、外键、枚举、价格单位、
假设标签、客户案例证据类型等。
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

PRICING_MODEL = {"subscription_seat", "subscription_tier", "usage_based", "token_based",
                 "api_based", "private_deployment_license", "project_delivery",
                 "outcome_based", "open_source", "hybrid", "unknown", "free"}
BILLING_PERIOD = {"monthly", "yearly", "usage_based", "one_time", "custom", "unknown"}
PRICING_VISIBILITY = {"public", "contact_sales", "not_public"}
PRICING_FACT_TYPE = {"public_fact", "company_claim", "third_party_estimate",
                     "contract_or_tender", "customer_reported", "analytical_judgment",
                     "illustrative_assumption"}

CASE_EVIDENCE = {"verified_public_record", "customer_reported", "vendor_reported",
                 "third_party_reported", "insufficient_evidence"}
CASE_REPORTED = {"customer_reported", "vendor_reported"}
CONFIDENCE = {"high", "medium", "low"}
AO_EVIDENCE = {"officially_claimed", "third_party_reported", "not_public"}

REVENUE_STREAM = {"SaaS_subscription", "seat_license", "usage_token", "API_consumption",
                  "private_deployment", "software_license", "project_delivery",
                  "customization", "outcome_based", "marketplace_revenue_share", "hybrid", "unknown"}
DELIVERY_MODE = {"public_cloud", "private_cloud", "on_premise", "hybrid", "managed_service", "unknown"}
RECURRING = {"recurring", "project_based", "mixed", "unknown"}
SCALABILITY = {"high", "medium", "low", "unknown"}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    results = []

    def add(level, msg):
        results.append((level, msg))

    try:
        companies = {c["company_id"] for c in load("companies.csv")}
        products = {p["product_id"] for p in load("products.csv")}
        sources = {s["source_id"] for s in load("sources.csv")}
    except FileNotFoundError as e:
        print(f"[FAIL] 依赖文件缺失: {e}")
        return 2

    def check_pk(table, pk_field, rows):
        ids = [r[pk_field] for r in rows]
        if len(ids) != len(set(ids)):
            add("FAIL", f"{table} 主键重复")
        add("PASS", f"{table} 记录数 = {len(rows)}")

    def check_sources(table, rows, pk_field):
        for r in rows:
            for sid in r.get("source_ids", "").split(","):
                sid = sid.strip()
                if sid and sid not in sources:
                    add("FAIL", f"{table} {r[pk_field]} source_id 无效: {sid}")

    # 1. customer_cases
    cases = load("customer_cases.csv")
    check_pk("customer_cases", "case_id", cases)
    for r in cases:
        if r["company_id"] and r["company_id"] not in ("无", "") and r["company_id"] not in companies:
            add("FAIL", f"customer_cases {r['case_id']} company_id 无效: {r['company_id']}")
        if r["product_id"] and r["product_id"] not in ("无", "") and r["product_id"] not in products:
            add("FAIL", f"customer_cases {r['case_id']} product_id 无效: {r['product_id']}")
        if r["evidence_status"] not in CASE_EVIDENCE:
            add("FAIL", f"customer_cases {r['case_id']} evidence_status 非法: {r['evidence_status']}")
        if r["confidence_level"] not in CONFIDENCE:
            add("FAIL", f"customer_cases {r['case_id']} confidence_level 非法")
        if r["customer_or_vendor_reported"] not in CASE_REPORTED:
            add("FAIL", f"customer_cases {r['case_id']} reported 非法: {r['customer_or_vendor_reported']}")
        # 未披露改善率不得伪造：improvement 为空或含明确标注时允许
    check_sources("customer_cases", cases, "case_id")
    add("PASS", "customer_cases 字段/枚举/外键校验完成")

    # 2. pricing_database
    pricing = load("pricing_database.csv")
    check_pk("pricing_database", "pricing_id", pricing)
    for r in pricing:
        if r["pricing_model"] not in PRICING_MODEL:
            add("FAIL", f"pricing_database {r['pricing_id']} pricing_model 非法: {r['pricing_model']}")
        if r["billing_period"] not in BILLING_PERIOD:
            add("FAIL", f"pricing_database {r['pricing_id']} billing_period 非法: {r['billing_period']}")
        if r["enterprise_pricing_visibility"] not in PRICING_VISIBILITY:
            add("FAIL", f"pricing_database {r['pricing_id']} visibility 非法")
        if r["fact_type"] not in PRICING_FACT_TYPE:
            add("FAIL", f"pricing_database {r['pricing_id']} fact_type 非法: {r['fact_type']}")
        if not r.get("price_unit", "").strip():
            add("FAIL", f"pricing_database {r['pricing_id']} price_unit 为空")
        if not r.get("currency", "").strip():
            add("FAIL", f"pricing_database {r['pricing_id']} currency 为空")
        # 无来源价格不得伪装公开价
        if r["list_price"] and r["list_price"] != "not_public" and not r.get("source_ids", "").strip():
            add("FAIL", f"pricing_database {r['pricing_id']} 有标价但无来源")
    check_sources("pricing_database", pricing, "pricing_id")
    add("PASS", "pricing_database 价格单位/币种/来源校验完成")

    # 3. business_models
    bm = load("business_models.csv")
    check_pk("business_models", "business_model_id", bm)
    for r in bm:
        if r["revenue_stream"] not in REVENUE_STREAM:
            add("FAIL", f"business_models {r['business_model_id']} revenue_stream 非法: {r['revenue_stream']}")
        if r["delivery_mode"] not in DELIVERY_MODE:
            add("FAIL", f"business_models {r['business_model_id']} delivery_mode 非法: {r['delivery_mode']}")
        if r["recurring_or_project"] not in RECURRING:
            add("FAIL", f"business_models {r['business_model_id']} recurring 非法")
        if r["scalability"] not in SCALABILITY:
            add("FAIL", f"business_models {r['business_model_id']} scalability 非法")
        if r["company_id"] not in companies:
            add("FAIL", f"business_models {r['business_model_id']} company_id 无效: {r['company_id']}")
        if r["product_id"] not in products:
            add("FAIL", f"business_models {r['business_model_id']} product_id 无效: {r['product_id']}")
    check_sources("business_models", bm, "business_model_id")
    add("PASS", "business_models 枚举/外键校验完成")

    # 4. cost_assumptions（必须是 illustrative_assumption）
    cost = load("cost_assumptions.csv")
    check_pk("cost_assumptions", "scenario_id", cost)
    numeric_fields = ["monthly_tasks", "avg_model_calls_per_task", "avg_input_tokens",
                      "avg_output_tokens", "input_price_per_million", "output_price_per_million",
                      "infrastructure_cost", "storage_cost", "human_review_cost",
                      "deployment_cost", "other_cost"]
    for r in cost:
        if r["fact_type"] != "illustrative_assumption":
            add("FAIL", f"cost_assumptions {r['scenario_id']} fact_type 必须为 illustrative_assumption")
        for f in numeric_fields:
            try:
                float(r[f])
            except (ValueError, TypeError):
                add("FAIL", f"cost_assumptions {r['scenario_id']} {f} 非数值")
    add("PASS", f"cost_assumptions 记录数 = {len(cost)}；假设标签与数值校验完成")

    # 5. agentops_products
    ao = load("agentops_products.csv")
    check_pk("agentops_products", "tool_id", ao)
    for r in ao:
        if r["evidence_status"] not in AO_EVIDENCE:
            add("FAIL", f"agentops_products {r['tool_id']} evidence_status 非法: {r['evidence_status']}")
    check_sources("agentops_products", ao, "tool_id")
    add("PASS", f"agentops_products 记录数 = {len(ao)}")

    n_fail = sum(1 for l, _ in results if l == "FAIL")
    n_pass = sum(1 for l, _ in results if l == "PASS")
    print("=" * 60)
    print("Round 3 数据校验报告")
    print("=" * 60)
    for lvl, msg in results:
        print(f"[{lvl:^5}] {msg}")
    print("-" * 60)
    print(f"汇总：PASS={n_pass}  FAIL={n_fail}")
    print("结论：" + ("FAIL —— 需修复" if n_fail else "PASS —— 全部通过"))
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
