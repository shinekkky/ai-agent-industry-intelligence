# 05 · 数据字典（data/ 各表字段说明）

> 本文说明 `data/` 下 5 张 CSV 的字段、数据类型、枚举值与表间关联。
> 数据库当前快照更新于 2026-12-29。字段规范以本文为准，与 [docs/03-data-schema.md](03-data-schema.md) 一致（本文为 Round 1 落库后的最终版）。

## 0. 通用约定

- 编码 UTF-8，逗号 `,` 为分隔符；字段内使用中文全角标点（，、）避免冲突。
- 空值/未知统一填 `未知`；不参与某表的关联时填 `无`。
- `last_updated`：格式 `YYYY-MM-DD`。
- 事实四分类（`fact_type`）：`公开事实` / `企业声明` / `第三方估算` / `分析`。

## 1. companies.csv（企业数据库）

| 字段 | 类型 | 说明 |
|------|------|------|
| company_id | string | 主键，`CO-001` 起 |
| company_name_cn | string | 中文名 |
| company_name_en | string | 英文名 |
| founded_year | string | 成立年份（`YYYY`，不确定填 `未知`） |
| hq_city | string | 总部城市 |
| company_type | string | 枚举：`综合科技与云平台厂商`/`大模型原生企业`/`SaaS与企业软件厂商`/`AI专业厂商`/`Agent创业公司` |
| financing_stage | string | 上市或融资状态（含交易所代码或轮次） |
| agent_products | string | 关联产品名（对应 products.csv） |
| market_layer | string | 所属市场层级，枚举：`L1`/`L2`/`L3`/`L4` 及其组合（见 §6） |
| target_customer | string | 主要目标客户 |
| application_scenario | string | 主要应用场景 |
| source_url | string | 代表来源链接 |
| evidence_level | string | 证据等级：`高`/`中`/`低` |
| data_completeness | string | 信息完整度：`完整`/`部分`/`低` |
| last_updated | string | 更新日期 |

## 2. products.csv（产品数据库）

| 字段 | 类型 | 说明 |
|------|------|------|
| product_id | string | 主键，`PR-001` 起 |
| company_id | string | 外键 → companies.company_id |
| product_name | string | 产品名 |
| product_type | string | 产品类型：`开发平台(低代码)`/`开发平台(企业级)`/`开发平台(开源)`/`通用个人助手`/`通用企业助手`/`通用智能体(任务执行)`/`多模态助手`/`垂直行业智能体`/`开源RAG引擎` |
| market_layer | string | 市场层级（同 §6） |
| target_customer | string | 目标客户（企业/开发者/个人/商家等） |
| target_user | string | 目标用户 |
| application_scenario | string | 应用场景 |
| core_capabilities | string | 核心能力 |
| model_support | string | 支持的底层模型 |
| tool_integration | string | 工具集成能力（`是`/`否`/`未知`） |
| mcp_support | string | 是否支持 MCP（`是`/`部分`/`未知`/`否`） |
| workflow_support | string | 是否支持工作流（`是`/`否`/`未知`） |
| multi_agent_support | string | 是否支持多 Agent（`是`/`否`/`未知`） |
| deployment_mode | string | 部署方式（SaaS/私有化/混合云/开源/App 等） |
| pricing_model | string | 收费方式（免费/订阅/按量计费/项目制/开源免费+企业版等） |
| pricing_details | string | 价格细节（注明来源，未知填未知） |
| product_status | string | 状态（`在营`/`已停服`/`未知`） |
| official_url | string | 官方链接 |
| source_id | string | 外键 → sources.source_id |
| evidence_level | string | 证据等级 |
| last_updated | string | 更新日期 |

## 3. events.csv（行业事件库）

| 字段 | 类型 | 说明 |
|------|------|------|
| event_id | string | 主键，`EV-001` 起 |
| date | string | 事件日期，`YYYY-MM` 或 `YYYY-MM-DD`（时间不明确仅保留年月） |
| company_id | string | 外键 → companies.company_id；无企业归属（政策/全球参照）填 `无` |
| product_id | string | 外键 → products.product_id；无产品归属填 `无` |
| event_type | string | 枚举：`产品发布`/`版本升级`/`开源发布`/`融资`/`并购`/`战略合作`/`战略发布`/`商业化进展`/`政策监管`/`市场进入`/`产品调整`/`技术突破`/`生态发展` |
| title | string | 事件标题 |
| description | string | 事件描述 |
| significance | string | 对竞争格局的意义（以 `[分析]` 标注） |
| fact_type | string | 事实四分类（企业自述数据须标 `企业声明`） |
| source_id | string | 外键 → sources.source_id |
| source_url | string | 来源链接 |
| backtracked | string | 是否回溯原始来源：`是`/`否` |
| last_updated | string | 更新日期 |

## 4. market_size.csv（市场规模与口径）

| 字段 | 类型 | 说明 |
|------|------|------|
| metric_id | string | 主键，`MK-001` 起 |
| metric_name | string | 指标名（含机构与口径） |
| value | string | 原始数值文字（如 `约212`、`突破5万亿`） |
| value_number | float | 纯数值（用于计算） |
| unit | string | 单位：`亿元`/`万亿元`/`个` 等 |
| stat_year | string | 统计/预测年份 |
| is_forecast | string | `实际(估算)`/`预测` |
| source_id | string | 外键 → sources.source_id |
| source_name | string | 研究机构名（二手转引须标注） |
| statistical_scope | string | 统计口径定义 |
| methodology_note | string | 机构方法说明或 CAGR |
| fact_type | string | 事实四分类（市场规模多为 `第三方估算`） |
| comparability | string | 与其他口径的可比性说明 |
| last_updated | string | 更新日期 |

## 5. sources.csv（来源注册表）

| 字段 | 类型 | 说明 |
|------|------|------|
| source_id | string | 主键，`SR-001` 起 |
| title | string | 来源标题 |
| publisher | string | 发布机构 |
| publisher_type | string | 枚举：`企业官方`/`政府/官方`/`研究机构`/`媒体`/`百科(二手)`/`开源仓库` |
| publish_date | string | 发布日期 |
| url | string | 链接 |
| access_date | string | 访问日期 |
| reliability | string | `高`/`中`/`低` |
| reliability_reason | string | 评级理由 |
| data_type | string | `定性`/`定量`/`定性+定量` |
| metrics_covered | string | 覆盖指标 |
| cited_in | string | 被引用模块/表 |
| last_updated | string | 更新日期 |

## 6. 市场层级（Layer）枚举

| 代码 | 含义 |
|------|------|
| L1 | 基础设施与开发平台 |
| L2 | 通用/平台型 Agent |
| L3 | 垂直应用 Agent |
| L4 | 具身与硬件 Agent |

## 7. 表间关联（数据血缘）

```
products.company_id → companies.company_id
products.source_id  → sources.source_id
events.company_id   → companies.company_id（`无` 表示无企业归属）
events.product_id   → products.product_id（`无` 表示无产品归属）
events.source_id    → sources.source_id
market_size.source_id → sources.source_id
```

## 8. 数据质量约束

- `company_id`、`product_id`、`event_id`、`metric_id`、`source_id` 各自唯一（主键不重复）。
- `products.company_id`、`events.company_id`（非 `无`）、`events.product_id`（非 `无`）、`events.source_id`、`market_size.source_id` 必须能在对应表找到。
- `company_id`/`product_id` 在 events 中填 `无` 表示无归属（政策事件、全球参照事件），不视为外键错误。
- 日期只允许 `YYYY`、`YYYY-MM`、`YYYY-MM-DD` 三种格式。
- 允许 `未知` 的字段：founded_year、hq_city、pricing_details、mcp_support 等，不判为错误。
