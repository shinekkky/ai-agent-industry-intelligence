# AI Agent Industry Intelligence

2024–2026 年中国 AI Agent 应用市场竞争格局、商业模式与发展机会研究。

一个面向商业分析 / 战略分析实习求职的可验证、可追溯、可复用的行业研究作品集。

## 项目目标

- **研究对象**：中国 AI Agent 应用市场（2024–2026），以 2023 年为基线年。
- **研究问题**：谁在竞争（竞争格局）、如何赚钱（商业模式）、需求在哪（客户与用户）、壁垒与机会在哪（战略判断）。
- **质量底线**：不编造任何市场规模、企业收入、用户数量、融资数据或产品功能；所有关键数据必须有来源、日期、统计口径和单位；严格区分「公开事实 / 企业声明 / 第三方估算 / 分析判断」。

## 数据库结构（5 张表）

| 表 | 文件 | 说明 |
|----|------|------|
| 企业数据库 | [data/companies.csv](data/companies.csv) | 21 家候选企业：主体、成立时间、类型、上市/融资状态、Agent 产品、市场层级、目标客户 |
| 产品数据库 | [data/products.csv](data/products.csv) | 21 个 Agent 产品：类型、能力、模型、工具/MCP/工作流/多 Agent 支持、部署、定价 |
| 行业事件库 | [data/events.csv](data/events.csv) | 48 条 2024–2026 行业事件：发布、融资、并购、政策、生态 |
| 市场规模数据 | [data/market_size.csv](data/market_size.csv) | 13 条多机构市场规模与口径对比（IDC/艾瑞/沙利文/艾媒/赛迪/信通院） |
| 来源注册表 | [data/sources.csv](data/sources.csv) | 53 条来源记录：机构、类型、链接、可信度评级 |

字段定义与表间关联见 [docs/05-round1-data-dictionary.md](docs/05-round1-data-dictionary.md)。

## 当前数据规模

- 企业 21 家、产品 21 个、事件 48 条、市场规模 13 条、来源 53 条。
- 事实四分类：公开事实 / 企业声明 / 第三方估算 / 分析。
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
│   └── 05-round1-data-dictionary.md # 数据字典（字段/枚举/关联）
├── data/                        # 结构化数据库（5 张 CSV）
├── analysis/                    # 分析产物（行业时间线等）
│   └── industry-timeline.md     # 2024–2026 行业发展脉络
├── scripts/                     # 数据校验脚本
│   └── validate_research_data.py
├── tests/                       # pytest 测试
│   └── test_research_data.py
├── verification/                # 数据质量报告
├── report/                      # 行业研究报告（待产出）
├── charts/                      # 行业分析图表（待产出）
└── ppt/                         # 管理层汇报 PPT（待产出）
```

## 数据质量

- 校验脚本：`python scripts/validate_research_data.py` → PASS（21 项检查通过，0 失败）。
- 自动化测试：`python -m pytest tests/` → 9 passed。
- 校验项：主键唯一、外键有效、必填字段、日期格式、市场规模数值与单位、预测/实际区分、事实分类与可信度枚举、事件去重。
- 详细结果见 [verification/data_quality_report.md](verification/data_quality_report.md)。

## 已完成内容

- 研究框架与对象定义（[docs/01](docs/01-research-framework.md)）。
- 研究方法与质量规范（[docs/02](docs/02-methodology.md)）。
- 5 张核心数据表落库（企业/产品/事件/市场规模/来源）。
- 2024–2026 行业发展时间线（[analysis/industry-timeline.md](analysis/industry-timeline.md)）。
- 数据校验脚本与 pytest 测试。
- 数据字典与数据质量报告。

## 待核验事项

- 艾媒、赛迪、信通院市场规模数据为二手转引，需回溯原始报告。
- 部分企业成立年份、总部城市为近似值或未知（如 FastGPT 总部）。
- 零一万物、阶跃星辰的 Agent 产品证据等级较低，需补充一阶产品证据。
- 部分产品定价标「未知」，需核验官方定价页。

## 剩余交付物

本作品集的完整交付还包括：15–20 页行业研究报告（`report/`）、行业分析图表（`charts/`）、3–5 页管理层汇报 PPT（`ppt/`），以及竞品矩阵、商业模式与战略分析（`analysis/`）。上述内容将基于当前数据库逐步产出。

## 快速入口

- 研究什么、不研究什么 → [docs/01-research-framework.md](docs/01-research-framework.md)
- 怎么研究、数据如何保证可信 → [docs/02-methodology.md](docs/02-methodology.md)
- 每个字段什么含义 → [docs/05-round1-data-dictionary.md](docs/05-round1-data-dictionary.md)
