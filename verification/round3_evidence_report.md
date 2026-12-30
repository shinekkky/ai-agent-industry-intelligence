# Round 3 证据审计与交付报告

> 数据快照：2026-12-30。校验工具：validate_round3.py + validate_round2.py + validate_research_data.py；pytest 29 项。

## 一、新增和修改文件

**新增数据表（5）**：customer_cases.csv、pricing_database.csv、business_models.csv、cost_assumptions.csv、agentops_products.csv。
**新增分析（7）**：customer-demand.md、pricing-models.md、business-model-analysis.md、cost-structure.md、commercialization-cases.md、commercialization-barriers.md、agentops-market.md；market-opportunities.md 追加评分附录。
**新增脚本（3）**：validate_round3.py、model_cost_scenarios.py、generate_round3_charts.py。
**新增测试（1）**：test_round3.py。**新增文档（2）**：docs/07-round3-methodology.md、本报告。
**新增图表（5）**：pricing_model_comparison / commercialization_landscape / cost_structure_scenarios / market_opportunity_matrix / agentops_competitive_landscape。
**修改**：sources.csv（新增 SR-060~SR-070）、README.md、docs/04-task-plan.md。

## 二、数据规模（真实数量）

| 数据 | 记录数 |
|------|--------|
| 定价数据 | 22 |
| 客户案例 | 11 |
| 商业模式 | 22 |
| 成本情景 | 3 |
| AgentOps 产品 | 10 |
| 新增来源 | 11（SR-060~SR-070） |

## 三、证据类型分布

| 证据类型 | 数量 | 说明 |
|---------|------|------|
| public_fact（公开标价/事实） | 11 | 定价表中的公开标价 |
| company_claim（企业披露） | 11 | 定价表中的 Contact Sales/未公开 |
| vendor_reported（客户案例·厂商自述） | 9 | 华为/蚂蚁/Dify/联想/探域/OpenAI/Microsoft |
| customer_reported（客户自述） | 1 | 快手内部降本 |
| verified_public_record（独立公开记录） | 0 | **无独立审计的公开合同/采购记录** |
| illustrative_assumption | 3 | 成本情景假设 |
| third_party_estimate | — | 市场规模（沿用 Round 1） |

## 四、客户案例证据质量分布

- 有客户名称：9 / 11。
- 有量化业务指标：5 / 11（客服场景：联想、快手、妙可蓝多、Ringg、Policybazaar）。
- 有公开合同金额：**0 / 11**。
- vendor_reported：9；customer_reported：1；独立审计：0。

## 五、公开定价覆盖率

- 有公开明确标价的产品：**4 / 22**（Kimi、豆包、扣子、腾讯 ADP）。
- 其余 18 个为 Contact Sales / not_public。

## 六、无法获得的数据清单

1. 11 个客户案例的公开合同金额——全部未披露。
2. 18/22 个产品的公开标价——多为 Contact Sales。
3. 独立审计的客户 ROI——无。
4. 国内 AgentOps 独立产品的定价与商业客户——未公开。
5. 各厂商毛利率/成本结构——无公开财务数据（未编造）。

## 七、成本模型假设说明

3 个情景（轻/中/高复杂度）均为 illustrative_assumption。关键输出：单任务成本 $0.006 / $0.106 / $1.31；人工审核占比 0% / 56.6% / 38.2%。

## 八、敏感性分析结果（关键）

- token 价格 −50%：轻量场景总成本 −21.8%，中等场景仅 −8.5%（因非推理成本占比高）。
- 人工审核 ×2：中等场景 +56.6%。
- 任务规模 ×10：总成本 +292%~+472%。
- **结论**：模型降价对复杂场景利润改善有限，人工审核与交付是非模型成本的核心。

## 九、主要商业化结论

1. 已形成真实付费需求，但集中在「客服」和「企业流程自动化」两个 ROI 可量化场景。
2. 最容易获收入的模式：项目制（企业软件）+ C 端订阅（通用 Agent）；最有长期潜力的：标准 SaaS + 按量 API。
3. 企业付费核心动机是「可量化的重复劳动降本 + 明确业务负责人」。
4. AgentOps 已形成萌芽市场但正被并购整合，中国独立供给稀缺，付费需求未充分验证。
5. 最大成本压力不是推理，而是人工审核 + 交付集成 + 运维。

## 十、研究局限性

1. 客户案例全为「成功案例」，幸存者偏差，无失败案例。
2. 量化指标均来自厂商/客户自述，无独立审计。
3. 定价数据点少，且多为标价非成交价。
4. 机会评分是分析判断，非客观统计。
5. 成本模型是演示假设，非真实经营数据。

## 十一、尚未解决的问题

1. 独立审计的合同/采购记录缺失。
2. 企业级 Agent 的成交价（非标价）不可得。
3. 中国 AgentOps 独立产品与商业客户证据不足。
4. 各厂商真实毛利率与成本结构不可得。
