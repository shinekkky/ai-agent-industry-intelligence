# AI Agent Industry Intelligence

2024–2026 年中国 AI Agent 应用市场竞争格局、商业模式与发展机会研究。

一个面向商业分析 / 战略分析实习求职的可验证、可追溯、可复用的行业研究作品集。

## 项目目标

- **研究对象**：中国 AI Agent 应用市场（2024–2026），以 2023 年为基线年。
- **研究问题**：谁在竞争（竞争格局）、如何赚钱（商业模式）、需求在哪（客户与用户）、壁垒与机会在哪（战略判断）。
- **质量底线**：不编造任何市场规模、企业收入、用户数量、融资数据或产品功能；所有关键数据必须有来源、日期、统计口径和单位；严格区分「公开事实 / 企业声明 / 第三方估算 / 分析判断」。

## 数据库结构（12 张表）

| 表 | 文件 | 说明 |
|----|------|------|
| 企业数据库 | [data/companies.csv](data/companies.csv) | 21 家候选企业：主体、成立时间、类型、上市/融资状态、Agent 产品、市场层级、目标客户 |
| 产品数据库 | [data/products.csv](data/products.csv) | 22 个 Agent 产品：类型、能力、模型、工具/MCP/工作流/多 Agent 支持、部署、定价 |
| 行业事件库 | [data/events.csv](data/events.csv) | 52 条 2024–2026 行业事件：发布、融资、并购、政策、生态 |
| 市场规模数据 | [data/market_size.csv](data/market_size.csv) | 13 条多机构市场规模与口径对比（IDC/艾瑞/沙利文/艾媒/赛迪/信通院） |
| 来源注册表 | [data/sources.csv](data/sources.csv) | 68 条来源记录：机构、类型、链接、可信度评级 |
| 竞品矩阵 | [data/competitive_matrix.csv](data/competitive_matrix.csv) | 22 个产品的定位、目标客户、生态集成、竞争范围（Round 2） |
| 能力矩阵 | [data/product_capabilities.csv](data/product_capabilities.csv) | 22 产品 × 6 维度 = 132 条能力证据记录（Round 2） |
| 客户案例库 | [data/customer_cases.csv](data/customer_cases.csv) | 11 个商业化客户案例：行业、场景、指标、证据质量（Round 3） |
| 定价数据库 | [data/pricing_database.csv](data/pricing_database.csv) | 22 个产品的定价模式、标价、币种、可见性（Round 3） |
| 商业模式库 | [data/business_models.csv](data/business_models.csv) | 22 个产品的收入流、交付方式、可扩展性（Round 3） |
| 成本假设 | [data/cost_assumptions.csv](data/cost_assumptions.csv) | 3 个成本情景假设（illustrative_assumption，Round 3） |
| AgentOps 产品 | [data/agentops_products.csv](data/agentops_products.csv) | 10 个 AgentOps/可观测性产品（Round 3） |

字段定义与表间关联见 [docs/05-round1-data-dictionary.md](docs/05-round1-data-dictionary.md)。

## 当前数据规模

- 企业 21 家、产品 22 个、事件 52 条、市场规模 13 条、来源 68 条。
- 竞品矩阵 22 条、能力矩阵 132 条（22 产品 × 6 维度）。
- 客户案例 11 条、定价 22 条、商业模式 22 条、成本情景 3 条、AgentOps 产品 10 条。
- 事实七分类（Round 3）：公开事实 / 企业声明 / 第三方估算 / 合同采购 / 客户披露 / 分析判断 / 演示假设。
- 数据已通过自动化校验（见下文「数据质量」）。

## 研究方法

- 桌面研究为主：企业官网、官方产品文档、财报/招股书、政府文件、权威研究机构报告、高质量媒体报道。
- 来源分层：官方一手资料 > 政府与监管 > 权威第三方研究 > 媒体 > 二手转载。
- 事实四分类强制标注，企业自述数据标「企业声明」，研究机构估算标「第三方估算」。
- 市场规模多口径比对，不拼接为单一时间序列。
- 详见 [docs/02-methodology.md](docs/02-methodology.md)。

## 目录结构

```
├── docs/                        # 研究框架、方法、数据字典
│   ├── 01-research-framework.md # 研究范围、对象定义、市场分类
│   ├── 02-methodology.md        # 研究方法、来源层级、质量规范
│   ├── 03-data-schema.md        # 数据结构与字段设计
│   ├── 05-round1-data-dictionary.md # 数据字典（字段/枚举/关联）
│   └── 06-round2-methodology.md # Round 2 方法论（分类/定位/能力评价）
├── data/                        # 结构化数据库（7 张 CSV）
├── analysis/                    # 分析产物
│   ├── industry-timeline.md     # 2024–2026 行业发展脉络
│   ├── player-landscape.md      # 玩家地图（四类 21 家）
│   ├── product-positioning.md   # 产品定位矩阵
│   ├── competitive-analysis.md  # 六维能力对比
│   ├── competitive-advantages.md # 12 维竞争优势
│   ├── market-opportunities.md  # 市场机会（含 Round 3 评分附录）
│   ├── customer-demand.md       # 客户需求与决策链（Round 3）
│   ├── pricing-models.md        # 定价体系（Round 3）
│   ├── business-model-analysis.md # 商业模式（Round 3）
│   ├── cost-structure.md        # 成本结构（Round 3）
│   ├── commercialization-cases.md # 商业化案例（Round 3）
│   ├── commercialization-barriers.md # 商业化障碍（Round 3）
│   └── agentops-market.md       # AgentOps 专项（Round 3）
├── scripts/                     # 校验、成本模型与图表脚本
│   ├── validate_research_data.py / validate_round2.py / validate_round3.py
│   ├── generate_capabilities.py / generate_charts.py / generate_round3_charts.py
│   └── model_cost_scenarios.py
├── tests/                       # pytest 测试（29 项）
├── verification/                # 数据质量与证据审计报告（Round 1/2/3）
├── charts/                      # 行业分析图表（8 张）
├── report/                      # 行业研究报告（待产出）
└── ppt/                         # 管理层汇报 PPT（待产出）
```

## 数据质量

- Round 1 校验：`python scripts/validate_research_data.py` → PASS（0 失败）。
- Round 2 校验：`python scripts/validate_round2.py` → PASS（0 失败）。
- Round 3 校验：`python scripts/validate_round3.py` → PASS（0 失败）。
- 自动化测试：`python -m pytest tests/` → 29 passed。
- 成本模型：`python scripts/model_cost_scenarios.py`（可复现，含敏感性分析）。
- 校验项：主键唯一、外键有效、枚举合法、价格币种与单位、合同金额与标价分离、假设数据标签、客户案例证据类型、图表存在性。
- 详细结果见 [verification/data_quality_report.md](verification/data_quality_report.md)、[verification/round2_evidence_report.md](verification/round2_evidence_report.md)、[verification/round3_evidence_report.md](verification/round3_evidence_report.md)。

## 已完成内容

- 研究框架与对象定义（[docs/01](docs/01-research-framework.md)）。
- 研究方法与质量规范（[docs/02](docs/02-methodology.md)）。
- 7 张数据表落库（企业/产品/事件/市场规模/来源/竞品矩阵/能力矩阵）。
- 2024–2026 行业发展时间线（[analysis/industry-timeline.md](analysis/industry-timeline.md)）。
- 玩家地图（[analysis/player-landscape.md](analysis/player-landscape.md)）——四类 21 家分类与竞争格局。
- 产品定位矩阵（[analysis/product-positioning.md](analysis/product-positioning.md)）。
- 六维能力对比（[analysis/competitive-analysis.md](analysis/competitive-analysis.md)）。
- 12 维竞争优势（[analysis/competitive-advantages.md](analysis/competitive-advantages.md)）。
- 六大市场机会（[analysis/market-opportunities.md](analysis/market-opportunities.md)）与商业化机会评分。
- 客户需求分析（[analysis/customer-demand.md](analysis/customer-demand.md)）。
- 定价体系（[analysis/pricing-models.md](analysis/pricing-models.md)）、商业模式（[analysis/business-model-analysis.md](analysis/business-model-analysis.md)）。
- 成本结构（[analysis/cost-structure.md](analysis/cost-structure.md)）与可复现成本情景模型。
- 商业化案例（[analysis/commercialization-cases.md](analysis/commercialization-cases.md)）与障碍（[analysis/commercialization-barriers.md](analysis/commercialization-barriers.md)）。
- AgentOps 专项研究（[analysis/agentops-market.md](analysis/agentops-market.md)）。
- 8 张行业分析图表（[charts/](charts/)）。
- 数据校验脚本、成本模型、图表脚本与 pytest 测试（29 项）。

## 待核验事项

- 艾媒、赛迪、信通院市场规模数据为二手转引，需回溯原始报告。
- 部分企业成立年份、总部城市为近似值或未知（如 FastGPT 总部）。
- 零一万物、阶跃星辰的 Agent 产品证据等级较低，需补充一阶产品证据。
- 部分产品定价标「未知」，需核验官方定价页。
- 能力矩阵中 56.1% 维度无公开证据（如实标 not_public，未臆断）。
- 57 条来源 URL 尚未逐条可访问性核验。

## 剩余交付物

本作品集的完整交付还包括：15–20 页行业研究报告（`report/`）、3–5 页管理层汇报 PPT（`ppt/`），以及商业模式与用户需求分析、行业趋势与战略建议（`analysis/`）。上述内容将基于当前数据库逐步产出。

## 快速入口

- 研究什么、不研究什么 → [docs/01-research-framework.md](docs/01-research-framework.md)
- 怎么研究、数据如何保证可信 → [docs/02-methodology.md](docs/02-methodology.md)
- 每个字段什么含义 → [docs/05-round1-data-dictionary.md](docs/05-round1-data-dictionary.md)
