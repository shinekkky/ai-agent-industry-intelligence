#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Agent 成本情景模型（可复现）。

读取 data/cost_assumptions.csv（illustrative_assumption 假设情景），
计算每个情景的：模型调用量、Token 用量、推理成本、基础设施、人工审核、
总成本、单任务成本，并做成本敏感性分析。

注意：所有输入均为 illustrative_assumption（演示假设），不是真实企业经营数据。
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")


def load_scenarios():
    with open(os.path.join(DATA, "cost_assumptions.csv"), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def compute(sc):
    tasks = float(sc["monthly_tasks"])
    calls = float(sc["avg_model_calls_per_task"])
    in_tok = float(sc["avg_input_tokens"])
    out_tok = float(sc["avg_output_tokens"])
    in_price = float(sc["input_price_per_million"]) / 1_000_000
    out_price = float(sc["output_price_per_million"]) / 1_000_000

    total_calls = tasks * calls
    total_in_tok = total_calls * in_tok
    total_out_tok = total_calls * out_tok
    inference_cost = total_in_tok * in_price + total_out_tok * out_price

    infra = float(sc["infrastructure_cost"])
    storage = float(sc["storage_cost"])
    human = float(sc["human_review_cost"])
    deploy = float(sc["deployment_cost"])
    other = float(sc["other_cost"])

    total_cost = inference_cost + infra + storage + human + deploy + other
    per_task = total_cost / tasks if tasks else 0
    return {
        "scenario": sc["scenario_name"],
        "total_calls": total_calls,
        "total_in_tok": total_in_tok,
        "total_out_tok": total_out_tok,
        "inference_cost": inference_cost,
        "infra": infra,
        "storage": storage,
        "human": human,
        "deploy": deploy,
        "other": other,
        "total_cost": total_cost,
        "per_task": per_task,
    }


def sensitivity(sc):
    """敏感性分析：token 价格降 50%、token 用量 +50%、调用次数 +50%、人工审核比例从 0 到有、任务规模 ×10。"""
    base = compute(sc)
    tasks = float(sc["monthly_tasks"])
    calls = float(sc["avg_model_calls_per_task"])
    in_tok = float(sc["avg_input_tokens"])
    out_tok = float(sc["avg_output_tokens"])
    in_price = float(sc["input_price_per_million"]) / 1_000_000
    out_price = float(sc["output_price_per_million"]) / 1_000_000

    variants = {}

    # 1. token 价格下降 50%
    c = base["total_calls"] * in_tok * (in_price * 0.5) + base["total_calls"] * out_tok * (out_price * 0.5)
    variants["token价格-50%"] = c + base["infra"] + base["storage"] + base["human"] + base["deploy"] + base["other"]

    # 2. token 用量 +50%
    c = base["total_calls"] * in_tok * 1.5 * in_price + base["total_calls"] * out_tok * 1.5 * out_price
    variants["token用量+50%"] = c + base["infra"] + base["storage"] + base["human"] + base["deploy"] + base["other"]

    # 3. 调用次数 +50%
    calls2 = calls * 1.5
    c = tasks * calls2 * in_tok * in_price + tasks * calls2 * out_tok * out_price
    variants["调用次数+50%"] = c + base["infra"] + base["storage"] + base["human"] + base["deploy"] + base["other"]

    # 4. 人工审核比例变化（从 0 到 human 成本翻倍）
    variants["人工审核=0"] = base["total_cost"] - base["human"]
    variants["人工审核×2"] = base["total_cost"] + base["human"]

    # 5. 任务规模 ×10
    c = tasks * 10 * calls * in_tok * in_price + tasks * 10 * calls * out_tok * out_price
    variants["任务规模×10"] = c + base["infra"] * 3 + base["storage"] * 3 + base["human"] * 3 + base["deploy"] + base["other"]

    return base, variants


def main():
    scenarios = load_scenarios()
    print("=" * 78)
    print("Agent 成本情景模型（illustrative_assumption，非真实经营数据）")
    print("=" * 78)
    for sc in scenarios:
        base, variants = sensitivity(sc)
        print(f"\n■ {base['scenario']}")
        print(f"  月度任务 {float(sc['monthly_tasks']):,.0f} 次 | 每次 {sc['avg_model_calls_per_task']} 次调用")
        print(f"  月度模型调用 {base['total_calls']:,.0f} 次 | 输入 {base['total_in_tok']:,.0f} tok | 输出 {base['total_out_tok']:,.0f} tok")
        print(f"  推理成本 ${base['inference_cost']:,.2f} | 基础设施 ${base['infra']:,.0f} | 人工审核 ${base['human']:,.0f} | 部署 ${base['deploy']:,.0f} | 其他 ${base['other']:,.0f}")
        print(f"  总成本 ${base['total_cost']:,.2f}/月 | 单任务成本 ${base['per_task']:.4f}")
        print("  敏感性分析（总成本）:")
        for k, v in variants.items():
            print(f"    - {k}: ${v:,.2f}  ({'+' if v > base['total_cost'] else ''}{(v-base['total_cost'])/base['total_cost']*100:+.1f}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
