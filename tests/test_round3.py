# -*- coding: utf-8 -*-
"""Round 3 商业化研究数据的 pytest 测试，含 Round 1/2 回归。"""

import importlib.util
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
CHARTS = os.path.join(ROOT, "charts")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


v1 = _load("validate_research_data", os.path.join(ROOT, "scripts", "validate_research_data.py"))
v2 = _load("validate_round2", os.path.join(ROOT, "scripts", "validate_round2.py"))
v3 = _load("validate_round3", os.path.join(ROOT, "scripts", "validate_round3.py"))


def load(name):
    import csv
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def data():
    return {
        "cases": load("customer_cases.csv"),
        "pricing": load("pricing_database.csv"),
        "bm": load("business_models.csv"),
        "cost": load("cost_assumptions.csv"),
        "agentops": load("agentops_products.csv"),
        "companies": load("companies.csv"),
        "products": load("products.csv"),
        "sources": load("sources.csv"),
    }


# —— Round 1/2/3 校验回归 ——
def test_round1_validation(data):
    assert v1.main() == 0


def test_round2_validation(data):
    assert v2.main() == 0


def test_round3_validation(data):
    assert v3.main() == 0


# —— 主键与外键 ——
def test_round3_primary_keys_unique(data):
    for name, key in [("cases", "case_id"), ("pricing", "pricing_id"),
                      ("bm", "business_model_id"), ("cost", "scenario_id"),
                      ("agentops", "tool_id")]:
        ids = [r[key] for r in data[name]]
        assert len(ids) == len(set(ids)), f"{name} 主键重复"


def test_round3_foreign_keys(data):
    companies = {c["company_id"] for c in data["companies"]}
    products = {p["product_id"] for p in data["products"]}
    sources = {s["source_id"] for s in data["sources"]}
    for r in data["pricing"]:
        if r["company_id"] not in ("", "无"):
            assert r["company_id"] in companies
    for r in data["bm"]:
        assert r["company_id"] in companies
        assert r["product_id"] in products
        for sid in r["source_ids"].split(","):
            assert sid.strip() in sources
    for r in data["cases"]:
        for sid in r["source_ids"].split(","):
            assert sid.strip() in sources


# —— 定价：合同金额与标价分离、币种单位 ——
def test_pricing_currency_and_unit(data):
    for r in data["pricing"]:
        assert r["currency"].strip(), "币种不得为空"
        assert r["price_unit"].strip(), "价格单位不得为空"


def test_no_list_price_without_source(data):
    for r in data["pricing"]:
        if r["list_price"] and r["list_price"] != "not_public":
            assert r["source_ids"].strip(), f"{r['pricing_id']} 有标价但无来源"


# —— 成本假设必须标注 illustrative_assumption ——
def test_cost_assumptions_labeled(data):
    for r in data["cost"]:
        assert r["fact_type"] == "illustrative_assumption", "成本假设必须标注 illustrative_assumption"


# —— 客户案例：不允许伪造改善率、证据类型明确 ——
def test_customer_cases_no_fabricated_improvement(data):
    valid_evidence = v3.CASE_EVIDENCE
    for r in data["cases"]:
        assert r["evidence_status"] in valid_evidence
        assert r["customer_or_vendor_reported"] in ("customer_reported", "vendor_reported")
        # 有 improvement 时必须有来源
        if r["improvement"] and r["improvement"] not in ("未知", ""):
            assert r["source_ids"].strip(), f"{r['case_id']} 有改善率但无来源"


# —— 成本模型可复现 + 敏感性分析 ——
def test_cost_model_reproducible():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "model_cost_scenarios.py")],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, f"成本模型运行失败: {r.stderr}"
    assert "单任务成本" in r.stdout
    assert "敏感性分析" in r.stdout


# —— 图表生成 ——
def test_round3_charts_generated():
    for name in ["pricing_model_comparison.png", "commercialization_landscape.png",
                 "cost_structure_scenarios.png", "market_opportunity_matrix.png",
                 "agentops_competitive_landscape.png"]:
        p = os.path.join(CHARTS, name)
        assert os.path.exists(p) and os.path.getsize(p) > 0, f"图表缺失或为空 {name}"
