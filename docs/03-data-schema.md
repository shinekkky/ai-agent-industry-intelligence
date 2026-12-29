# 03 · 数据结构与字段设计

> 状态：Round 0 产出。本文是 `data/` 下所有 CSV 的字段规范（单一事实来源）。
> 原则：字段一旦确定不反复修改；后续只做「填行」，不做「改表」。确需扩展时，新增字段并在此文档同步登记，不删除既有字段。

## 0. 通用约定

- 编码：UTF-8。
- ID 规则：`CO-001`（企业）、`PR-001`（产品）、`EV-001`（事件）、`MK-001`（市场数据）、`SR-001`（来源）。
- 空值/未知：统一填 `未知`（中文字符串），不填空字符串，以便与「遗漏」区分。
- `fact_type` 枚举：`公开事实` / `企业声明` / `第三方估算` / `分析`。
- `last_updated`：格式 `Round N · YYYY-MM-DD`。

## 1. 企业数据库 `data/companies.csv`

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| company_id | string | 企业 ID | CO-001 |
| company_name_cn | string | 中文名 | 字节跳动 |
| company_name_en | string | 英文名/拼音，未知填未知 | ByteDance |
| parent_group | string | 母公司/集团（关联公司归属），无填独立 | 字节跳动 |
| founded_year | int | 成立年份，未知填 0 | 2012 |
| hq_city | string | 总部城市 | 北京 |
| company_type | string | 平台大厂/创业公司/传统软件/硬件/其他 | 平台大厂 |
| financing_stage | string | 融资阶段，公开信息缺失填未知 | 已上市 / C轮 / 未知 |
| key_investors | string | 主要投资方（注明来源），未知填未知 | 红杉中国等 |
| employee_count | string | 员工数（注明口径+来源），未知填未知 | 未知 |
| is_public | string | 是/否/未知 | 否 |
| agent_category | string | 主营 Agent 品类（对应框架 Layer/Scenario） | L2·个人助理 |
| agent_products | string | 关联产品 ID 列表（分号分隔） | PR-001;PR-002 |
| fact_type | string | 本条记录的事实类型（企业基本面多为公开事实） | 公开事实 |
| source_id | string | 主来源 ID（关联 sources.csv） | SR-001 |
| data_completeness | string | 完整/部分/低 | 部分 |
| last_updated | string | 更新时间 | Round 1 · 2026-12-29 |

## 2. 产品数据库 `data/products.csv`

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| product_id | string | 产品 ID | PR-001 |
| product_name | string | 产品名 | 豆包 |
| company_id | string | 所属企业 ID（关联 companies.csv） | CO-001 |
| category | string | 品类（Layer + Scenario 标签） | L2·个人助理 |
| launch_date | string | 发布时间，格式 YYYY-MM-DD，未知填未知 | 2024-05 |
| target_user | string | 目标用户（个人/企业/开发者/混合） | 个人+企业 |
| pricing_model | string | 免费/订阅/按量API/项目制/混合/未知 | 免费+订阅 |
| pricing_detail | string | 价格区间或档位（注明来源与日期） | 见来源 SR-0XX |
| key_features | string | 核心功能（逐条注明来源） | 多轮对话、工具调用… |
| tech_base | string | 底层模型/技术底座 | 自研大模型 |
| official_url | string | 官方产品页 URL | https://… |
| distribution | string | 分发渠道（应用商店/官网/企业版等） | App 应用商店 |
| status | string | 在营/停运/未知 | 在营 |
| fact_type | string | 事实类型 | 公开事实 |
| source_id | string | 主来源 ID | SR-0XX |
| data_completeness | string | 完整/部分/低 | 部分 |
| last_updated | string | 更新时间 | Round 2 · 2026-12-29 |

## 3. 行业事件库 `data/events.csv`

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| event_id | string | 事件 ID | EV-001 |
| date | string | 事件日期 YYYY-MM-DD | 2024-08-05 |
| company_id | string | 关联企业 ID（无填无） | CO-001 |
| product_id | string | 关联产品 ID（无填无） | PR-001 |
| event_type | string | 融资/产品发布/战略合作/政策/人事/市场进入/其他 | 产品发布 |
| title | string | 事件标题 | 扣子上线 XXX 功能 |
| description | string | 事件描述 | … |
| significance | string | 对竞争格局的意义（[分析] 判断，需注明） | 见下 |
| fact_type | string | 事实类型 | 公开事实 |
| source_id | string | 主来源 ID | SR-0XX |
| source_url | string | 来源链接 | https://… |
| backtracked | string | 是否回溯原始来源：是/否 | 是 |
| last_updated | string | 更新时间 | Round 1 · 2026-12-29 |

> 说明：`significance` 为分析判断字段，与 `fact_type`（描述事件本身的事实类型）分开，避免把「事实」与「解读」混为一谈。

## 4. 市场规模与口径数据 `data/market_size.csv`

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| metric_id | string | 数据 ID | MK-001 |
| metric_name | string | 指标名 | 中国 AI Agent 市场规模 |
| value | string | 数值（含单位说明，非纯数字，避免口径歧义） | 见 statistical_scope |
| value_number | float | 纯数值（用于计算，单位见 unit） | 500.0 |
| unit | string | 单位（亿元/万美元/家等） | 亿元 |
| stat_year | string | 统计/预测年度 | 2025 |
| is_forecast | string | 实际/预测 | 预测 |
| source_id | string | 来源 ID | SR-0XX |
| source_name | string | 来源机构名 | 艾瑞咨询 |
| statistical_scope | string | 统计口径定义（原文摘录或转述） | 含 X 层，不含硬件 |
| methodology_note | string | 机构方法说明（若有） | 机构未披露 |
| fact_type | string | 事实类型（市场规模多为第三方估算） | 第三方估算 |
| comparability | string | 与其他口径可比性说明（[分析]） | 见下 |
| last_updated | string | 更新时间 | Round 1 · 2026-12-29 |

## 5. 来源注册表 `data/sources.csv`

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| source_id | string | 来源 ID | SR-001 |
| title | string | 来源标题 | 字节跳动官网-豆包产品页 |
| publisher | string | 发布机构 | 字节跳动 |
| publisher_type | string | 企业官方/财报/政府/媒体/第三方研究/访谈/其他 | 企业官方 |
| publish_date | string | 发布日期 YYYY-MM-DD | 2025-03-01 |
| url | string | 链接 | https://… |
| access_date | string | 访问日期 YYYY-MM-DD | 2026-12-29 |
| reliability | string | 高/中/低 | 高 |
| reliability_reason | string | 评级理由 | 官方一手 |
| data_type | string | 定性/定量/混合 | 定量 |
| metrics_covered | string | 覆盖指标 | 定价、功能 |
| cited_in | string | 被引用的模块/表 | products.csv |
| last_updated | string | 更新时间 | Round 1 · 2026-12-29 |

## 6. 关联关系（数据血缘）

```
companies.csv.company_id  ←  products.csv.company_id
companies.csv.company_id  ←  events.csv.company_id
products.csv.product_id   ←  events.csv.product_id
sources.csv.source_id     ←  companies/products/events/market_size 各表的 source_id
market_size.csv.source_id ←  sources.csv.source_id
```

## 7. 扩展规则

- 新增字段：在本文登记字段名、类型、说明，并同步更新对应 CSV 表头。
- 不删除既有字段（保证历史数据可读）。
- 新增表：在本文追加一节，并在 `README.md` 目录结构中登记。
