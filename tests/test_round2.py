# -*- coding: utf-8 -*-
"""Round 2 的 pytest 测试：竞品矩阵、能力矩阵、产品覆盖、图表与 Round 1 回归。"""

import importlib.util
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
CHARTS = os.path.join(ROOT, "charts")


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


validate_r1 = _load_module("validate_research_data", os.path.join(ROOT, "scripts", "validate_research_data.py"))
validate_r2 = _load_module("validate_round2", os.path.join(ROOT, "scripts", "validate_round2.py"))


def load(name):
    import csv
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def data():
    return {
        "companies": load("companies.csv"),
        "products": load("products.csv"),
        "sources": load("sources.csv"),
        "competitive_matrix": load("competitive_matrix.csv"),
        "product_capabilities": load("product_capabilities.csv"),
    }


def test_round1_validation_regression():
    """Round 1 校验脚本回归：应返回 0（全部通过）。"""
    assert validate_r1.main() == 0


def test_round2_validation_passes():
    """Round 2 校验脚本应返回 0。"""
    assert validate_r2.main() == 0


def test_22_products_covered(data):
    products = {p["product_id"] for p in data["products"]}
    cm = {r["product_id"] for r in data["competitive_matrix"]}
    assert products == cm, "竞品矩阵必须覆盖全部 22 个产品且无多余"


def test_product_company_association(data):
    companies = {c["company_id"] for c in data["companies"]}
    for r in data["competitive_matrix"]:
        assert r["company_id"] in companies, f"{r['product_id']} 关联企业无效"


def test_capability_matrix_completeness(data):
    products = {p["product_id"] for p in data["products"]}
    combos = {(r["product_id"], r["capability_dimension"]) for r in data["product_capabilities"]}
    assert len(data["product_capabilities"]) == 22 * 6
    assert len(combos) == 22 * 6, "能力矩阵组合必须无重复且完整"
    assert all(c[0] in products for c in combos)


def test_capability_status_enum(data):
    valid = validate_r2.EVIDENCE_STATUS
    for r in data["product_capabilities"]:
        assert r["evidence_status"] in valid, f"非法能力状态 {r['evidence_status']}"


def test_source_ids_valid(data):
    sources = {s["source_id"] for s in data["sources"]}
    for r in data["competitive_matrix"]:
        for sid in r["source_ids"].split(","):
            sid = sid.strip()
            assert sid in sources, f"竞品矩阵来源无效 {sid}"
    for r in data["product_capabilities"]:
        for sid in r["source_ids"].split(","):
            sid = sid.strip()
            assert sid in sources, f"能力矩阵来源无效 {sid}"


def test_no_duplicate_records(data):
    cm_ids = [r["product_id"] for r in data["competitive_matrix"]]
    assert len(cm_ids) == len(set(cm_ids)), "竞品矩阵产品重复"
    cap_keys = [(r["product_id"], r["capability_dimension"]) for r in data["product_capabilities"]]
    assert len(cap_keys) == len(set(cap_keys)), "能力矩阵记录重复"


def test_charts_generated():
    for name in ["player_landscape.png", "product_positioning.png", "competitive_matrix.png"]:
        p = os.path.join(CHARTS, name)
        assert os.path.exists(p) and os.path.getsize(p) > 0, f"图表缺失或为空 {name}"
