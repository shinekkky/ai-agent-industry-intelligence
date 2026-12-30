# 07 · Round 3 方法论：商业化、定价与成本研究

> 记录 Round 3 的数据收集、来源优先级、证据分类、定价处理、客户案例筛选、ROI 处理、成本假设、机会评分与 AgentOps 分类规则。

## 1. 证据分类（七类，区别于 Round 1 四分类）

| 类型 | 含义 |
|------|------|
| public_fact | 公开事实（官方标价、公开政策、公开并购） |
| company_claim | 企业官方披露或宣传 |
| third_party_estimate | 第三方机构估算 |
| contract_or_tender | 合同、招投标或采购信息 |
| customer_reported | 客户公开披露 |
| analytical_judgment | 分析判断 |
| illustrative_assumption | 仅用于模型演示的假设 |

## 2. 定价信息处理规则

- 仅记录有来源支持的实际公开标价（list_price）；官网显示 Contact Sales 记 not_public，不猜测。
- 标价 ≠ 成交价；不同币种/计价单位不直接相加或排名。
- 免费/开源产品也要记录其商业化方式是否公开。
- 合同金额与产品标价字段严格分离（customer_cases.contract_value 仅在真实采购金额公开时填写，产品标价不填入）。

## 3. 客户案例筛选标准

- customer_name 仅在客户名称被公开披露时填写，否则留空。
- 优先有客户名称 + 场景 + 部署 + 业务指标的案例。
- business_metric/baseline/after_value/improvement 仅在来源提供充分信息时填写，不自行推测。
- 区分 customer_reported 与 vendor_reported；厂商宣传不当作客户独立披露。
- 证据不足时如实报告，不为凑数量降低质量。

## 4. ROI 指标处理

- ROI 需具备时间与口径信息（measurement_period）。
- 客户案例中的效率提升不直接当作可复现行业平均值。
- 未披露的合同金额不臆测。

## 5. 成本模型假设

- 所有成本情景输入标注 illustrative_assumption（非真实经营数据）。
- 脚本可复现（scripts/model_cost_scenarios.py），含敏感性分析（token 价格、用量、调用次数、人工审核、任务规模）。

## 6. 机会评分方法

- 11 场景 × 9 维度，1–5 分。
- 评分是 analytical_judgment，不是客观市场统计；写清依据与局限，证据不足标 unknown。
- 分数不得相加后称为市场规模或市场份额。

## 7. AgentOps 产品分类规则

- 区分 Agent 专属（LangSmith/Langfuse/Braintrust/Galileo）与相邻（LLMOps/APM/云厂商内置）。
- 不把 LLMOps 产品一律标为 AgentOps。
- 不因公开产品少就断言空白市场。

## 8. 数据局限性与复现

- 无公开数据写 not_public / unavailable，保留空值并记录缺口。
- 复现：`python scripts/validate_round3.py`、`python scripts/model_cost_scenarios.py`、`python scripts/generate_round3_charts.py`、`python -m pytest tests/`。
