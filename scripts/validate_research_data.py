#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""研究数据库质量校验脚本（仅用 Python 标准库）。

校验 data/ 下 5 张 CSV：
  companies.csv / products.csv / events.csv / market_size.csv / sources.csv

输出每张表记录数，并检查：主键唯一、外键有效、必填字段、日期格式、
市场规模数值与单位、事实四分类、证据等级与可靠性枚举。

规则要点：
  - 允许"未知"的字段不判为错误（见 ALLOW_UNKNOWN）。
  - events 中 company_id/product_id 填"无"表示无归属，不判外键错误。

退出码：0 = 全部通过；1 = 存在 FAIL；2 = 文件缺失等致命错误。
"""

import csv
import os
import re
import sys

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

DATE_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")

# 允许为"未知"的字段（不判为缺失/错误）
ALLOW_UNKNOWN = {
    "founded_year", "hq_city", "pricing_details", "mcp_support",
    "workflow_support", "multi_agent_support", "tool_integration",
    "pricing_model", "official_url", "source_id", "source_url",
    "key_investors", "employee_count", "company_name_en",
}

FACT_TYPES = {"公开事实", "企业声明", "第三方估算", "分析"}
RELIABILITY = {"高", "中", "低"}
FORECAST = {"实际(估算)", "预测"}
EVIDENCE = {"高", "中", "低"}

def read_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def main():
    files = {
        "companies": os.path.join(DATA_DIR, "companies.csv"),
        "products": os.path.join(DATA_DIR, "products.csv"),
        "events": os.path.join(DATA_DIR, "events.csv"),
        "market_size": os.path.join(DATA_DIR, "market_size.csv"),
        "sources": os.path.join(DATA_DIR, "sources.csv"),
    }

    results = []  # (level, table, message)

    def add(level, table, msg):
        results.append((level, table, msg))

    tables = {}
    missing = False
    for name, path in files.items():
        if not os.path.exists(path):
            add("FAIL", name, f"文件缺失: {path}")
            missing = True
            tables[name] = []
        else:
            tables[name] = read_csv(path)
            add("PASS", name, f"记录数 = {len(tables[name])}")

    if missing:
        print_results(results)
        return 2

    # 主键集合
    pk_sets = {
        "companies": {r["company_id"] for r in tables["companies"] if r.get("company_id")},
        "products": {r["product_id"] for r in tables["products"] if r.get("product_id")},
        "events": {r["event_id"] for r in tables["events"] if r.get("event_id")},
        "market_size": {r["metric_id"] for r in tables["market_size"] if r.get("metric_id")},
        "sources": {r["source_id"] for r in tables["sources"] if r.get("source_id")},
    }

    # ---- 主键重复检查 ----
    pk_fields = {
        "companies": "company_id", "products": "product_id",
        "events": "event_id", "market_size": "metric_id", "sources": "source_id",
    }
    for name, field in pk_fields.items():
        seen = set()
        dup = set()
        for r in tables[name]:
            v = r.get(field, "").strip()
            if v in seen:
                dup.add(v)
            seen.add(v)
        if dup:
            add("FAIL", name, f"主键重复: {sorted(dup)}")
        else:
            add("PASS", name, f"主键唯一（{len(seen)} 条）")

    # ---- 必填字段检查 ----
    required = {
        "companies": ["company_id", "company_name_cn", "company_type", "market_layer"],
        "products": ["product_id", "company_id", "product_name", "product_type", "market_layer"],
        "events": ["event_id", "date", "event_type", "title", "fact_type", "source_id"],
        "market_size": ["metric_id", "metric_name", "unit", "stat_year", "is_forecast", "source_id", "fact_type"],
        "sources": ["source_id", "title", "publisher", "publisher_type", "url", "reliability"],
    }
    for name, fields in required.items():
        bad = 0
        for r in tables[name]:
            for f in fields:
                if f not in r or not str(r[f]).strip():
                    bad += 1
                    add("FAIL", name, f"{r.get(pk_fields[name], '?')} 必填字段为空: {f}")
                    break
        if bad == 0:
            add("PASS", name, "必填字段完整")

    # ---- 外键检查 ----
    # products.company_id -> companies
    for r in tables["products"]:
        if r["company_id"] and r["company_id"] not in pk_sets["companies"]:
            add("FAIL", "products", f"{r['product_id']} 外键 company_id 无效: {r['company_id']}")
    # products.source_id -> sources
    for r in tables["products"]:
        sid = r.get("source_id", "").strip()
        if sid and sid != "未知" and sid not in pk_sets["sources"]:
            add("FAIL", "products", f"{r['product_id']} 外键 source_id 无效: {sid}")
    # events.company_id -> companies (允许"无")
    for r in tables["events"]:
        cid = r.get("company_id", "").strip()
        if cid and cid != "无" and cid not in pk_sets["companies"]:
            add("FAIL", "events", f"{r['event_id']} 外键 company_id 无效: {cid}")
    # events.product_id -> products (允许"无")
    for r in tables["events"]:
        pid = r.get("product_id", "").strip()
        if pid and pid != "无" and pid not in pk_sets["products"]:
            add("FAIL", "events", f"{r['event_id']} 外键 product_id 无效: {pid}")
    # events.source_id -> sources
    for r in tables["events"]:
        sid = r.get("source_id", "").strip()
        if sid and sid not in pk_sets["sources"]:
            add("FAIL", "events", f"{r['event_id']} 外键 source_id 无效: {sid}")
    # market_size.source_id -> sources
    for r in tables["market_size"]:
        sid = r.get("source_id", "").strip()
        if sid and sid not in pk_sets["sources"]:
            add("FAIL", "market_size", f"{r['metric_id']} 外键 source_id 无效: {sid}")
    add("PASS", "fk", "外键校验完成（companies/products/events/market_size → sources）")

    # ---- 日期格式检查 ----
    date_fields = {"events": "date", "sources": "publish_date"}
    for name, f in date_fields.items():
        bad = 0
        for r in tables[name]:
            v = str(r.get(f, "")).strip()
            if v and not DATE_RE.match(v):
                bad += 1
                add("FAIL", name, f"{r.get(pk_fields[name], '?')} 日期格式非法: {v!r}")
        if bad == 0:
            add("PASS", name, f"{f} 日期格式合法")

    # ---- 市场规模数值与单位 ----
    for r in tables["market_size"]:
        mid = r["metric_id"]
        if not str(r.get("unit", "")).strip():
            add("FAIL", "market_size", f"{mid} 单位为空")
        try:
            float(r["value_number"])
        except (ValueError, TypeError):
            add("FAIL", "market_size", f"{mid} value_number 非数值: {r.get('value_number')!r}")
        if r.get("is_forecast", "") not in FORECAST:
            add("FAIL", "market_size", f"{mid} is_forecast 非法: {r.get('is_forecast')!r}")
        if r.get("fact_type", "") not in FACT_TYPES:
            add("FAIL", "market_size", f"{mid} fact_type 非法: {r.get('fact_type')!r}")
    add("PASS", "market_size", "数值/单位/预测标记/事实分类校验完成")

    # ---- 枚举校验 ----
    for r in tables["events"]:
        if r.get("fact_type", "") not in FACT_TYPES:
            add("FAIL", "events", f"{r['event_id']} fact_type 非法: {r.get('fact_type')!r}")
    for r in tables["sources"]:
        if r.get("reliability", "") not in RELIABILITY:
            add("FAIL", "sources", f"{r['source_id']} reliability 非法: {r.get('reliability')!r}")
    for name in ("companies", "products"):
        for r in tables[name]:
            if r.get("evidence_level", "") and r["evidence_level"] not in EVIDENCE:
                add("FAIL", name, f"{r.get(pk_fields[name], '?')} evidence_level 非法: {r.get('evidence_level')!r}")
    add("PASS", "enum", "fact_type/reliability/evidence_level 枚举校验完成")

    # ---- 事件重复检测（title + date + company_id 相同视为重复）----
    seen_events = {}
    for r in tables["events"]:
        key = (r["date"], r["company_id"], r["title"])
        if key in seen_events:
            add("WARNING", "events", f"疑似重复事件: {r['event_id']} 与 {seen_events[key]}（date+company+title 相同）")
        else:
            seen_events[key] = r["event_id"]
    add("PASS", "events", "重复事件检测完成")

    print_results(results)
    return 0 if not any(lvl == "FAIL" for lvl, _, _ in results) else 1


def print_results(results):
    print("=" * 70)
    print("研究数据库质量校验报告")
    print("=" * 70)
    n_pass = sum(1 for l, _, _ in results if l == "PASS")
    n_warn = sum(1 for l, _, _ in results if l == "WARNING")
    n_fail = sum(1 for l, _, _ in results if l == "FAIL")
    for lvl, table, msg in results:
        print(f"[{lvl:^7}] {table:<12} {msg}")
    print("-" * 70)
    print(f"汇总：PASS={n_pass}  WARNING={n_warn}  FAIL={n_fail}")
    if n_fail:
        print("结论：FAIL —— 存在需修复的问题")
    elif n_warn:
        print("结论：PASS（含 WARNING，建议人工复核）")
    else:
        print("结论：PASS —— 全部通过")


if __name__ == "__main__":
    sys.exit(main())
