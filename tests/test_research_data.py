# -*- coding: utf-8 -*-
"""研究数据库的 pytest 测试，对应 scripts/validate_research_data.py 的校验逻辑。"""

import importlib.util
import os
import sys

import pytest

SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "scripts", "validate_research_data.py",
)
spec = importlib.util.spec_from_file_location("validate_research_data", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

DATA_DIR = mod.DATA_DIR


def load(name):
    return mod.read_csv(os.path.join(DATA_DIR, name))


@pytest.fixture(scope="module")
def data():
    return {n: load(n + ".csv") for n in
            ["companies", "products", "events", "market_size", "sources"]}


def test_all_csv_parseable(data):
    """每张表至少应能解析且非空。"""
    for name, rows in data.items():
        assert len(rows) > 0, f"{name}.csv 为空或解析失败"


def test_primary_keys_unique(data):
    pk = {
        "companies": "company_id", "products": "product_id",
        "events": "event_id", "market_size": "metric_id", "sources": "source_id",
    }
    for name, field in pk.items():
        ids = [r[field] for r in data[name]]
        assert len(ids) == len(set(ids)), f"{name} 主键重复"


def test_foreign_keys_valid(data):
    companies = {r["company_id"] for r in data["companies"]}
    products = {r["product_id"] for r in data["products"]}
    sources = {r["source_id"] for r in data["sources"]}
    for r in data["products"]:
        assert r["company_id"] in companies, f"{r['product_id']} company_id 无效"
        if r.get("source_id", "").strip() not in ("", "未知"):
            assert r["source_id"] in sources, f"{r['product_id']} source_id 无效"
    for r in data["events"]:
        if r["company_id"] not in ("", "无"):
            assert r["company_id"] in companies, f"{r['event_id']} company_id 无效"
        if r["product_id"] not in ("", "无"):
            assert r["product_id"] in products, f"{r['event_id']} product_id 无效"
        assert r["source_id"] in sources, f"{r['event_id']} source_id 无效"
    for r in data["market_size"]:
        assert r["source_id"] in sources, f"{r['metric_id']} source_id 无效"


def test_required_fields_present(data):
    required = {
        "companies": ["company_id", "company_name_cn", "company_type", "market_layer"],
        "products": ["product_id", "company_id", "product_name", "product_type"],
        "events": ["event_id", "date", "event_type", "title", "fact_type", "source_id"],
        "market_size": ["metric_id", "metric_name", "unit", "stat_year", "is_forecast", "source_id"],
        "sources": ["source_id", "title", "publisher", "publisher_type", "url", "reliability"],
    }
    for name, fields in required.items():
        for r in data[name]:
            for f in fields:
                assert str(r.get(f, "")).strip(), f"{name} 行缺必填字段 {f}"


def test_date_format(data):
    for r in data["events"]:
        assert mod.DATE_RE.match(str(r["date"]).strip()), f"{r['event_id']} 日期非法: {r['date']!r}"
    for r in data["sources"]:
        v = str(r.get("publish_date", "")).strip()
        if v:
            assert mod.DATE_RE.match(v), f"{r['source_id']} 日期非法: {v!r}"


def test_market_size_value_and_unit(data):
    for r in data["market_size"]:
        assert str(r["unit"]).strip(), f"{r['metric_id']} 单位为空"
        float(r["value_number"])
        assert r["is_forecast"] in mod.FORECAST
        assert r["fact_type"] in mod.FACT_TYPES


def test_fact_type_enum(data):
    for r in data["events"]:
        assert r["fact_type"] in mod.FACT_TYPES, f"{r['event_id']} fact_type 非法"


def test_reliability_and_evidence_enum(data):
    for r in data["sources"]:
        assert r["reliability"] in mod.RELIABILITY, f"{r['source_id']} reliability 非法"
    for name in ("companies", "products"):
        for r in data[name]:
            if r.get("evidence_level", "").strip():
                assert r["evidence_level"] in mod.EVIDENCE


def test_event_no_duplicate(data):
    seen = {}
    for r in data["events"]:
        key = (r["date"], r["company_id"], r["title"])
        assert key not in seen, f"疑似重复事件 {r['event_id']} 与 {seen.get(key)}"
        seen[key] = r["event_id"]
