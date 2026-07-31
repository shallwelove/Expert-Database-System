# 数据字典

## 1. 设计原则

- 专家主数据以“可追溯、可维护、可检索”为核心
- 字段必须记录来源、更新时间和维护责任人
- 敏感字段默认不进入开发样例数据
- 自动补全结果必须标记为“待人工确认”

## 2. 核心实体

### 2.1 Expert 专家

| 字段 | 类型 | 必填 | 说明 | 敏感级别 |
|---|---|---:|---|---|
| id | string/int | 是 | 系统内部唯一 ID | 低 |
| name | string | 是 | 专家姓名；开发样例需脱敏 | 高 |
| organization | string | 否 | 所在单位 | 中 |
| department | string | 否 | 院系、部门、机构 | 中 |
| title | string | 否 | 职称、职务 | 中 |
| research_fields | list/string | 否 | 研究方向 | 中 |
| expertise_summary | text | 否 | 专长摘要 | 中 |
| contact_info | object/string | 否 | 联系方式；默认不进入样例 | 高 |
| data_sources | list | 是 | 数据来源 | 中 |
| owner | string | 否 | 维护责任人 | 中 |
| updated_at | datetime | 是 | 最近更新时间 | 低 |
| status | enum | 是 | active / inactive / pending_review | 低 |

### 2.2 Tag 标签

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| id | string/int | 是 | 标签 ID |
| name | string | 是 | 标签名称 |
| category | enum | 是 | domain / annotation / activity / cooperation / custom |
| description | text | 否 | 标签说明 |
| source | enum | 是 | manual / rule / agent_suggested |
| confirmed | boolean | 是 | 是否已人工确认 |

### 2.3 CommunicationRecord 沟通记录

| 字段 | 类型 | 必填 | 说明 | 敏感级别 |
|---|---|---:|---|---|
| id | string/int | 是 | 记录 ID | 低 |
| expert_id | string/int | 是 | 关联专家 | 中 |
| record_type | enum | 是 | meeting / visit / survey / call / email / other | 低 |
| occurred_at | date | 是 | 发生日期 | 低 |
| summary | text | 是 | 摘要；避免写入隐私细节 | 中 |
| next_action | text | 否 | 下一步动作 | 中 |
| owner | string | 是 | 记录人/维护人 | 中 |
| related_project | string | 否 | 关联项目或活动 | 中 |

### 2.4 ProjectOutcome 项目成果

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| id | string/int | 是 | 成果 ID |
| expert_id | string/int | 是 | 关联专家 |
| outcome_type | enum | 是 | project / standard / paper / patent / activity / other |
| title | string | 是 | 成果名称 |
| role | string | 否 | 专家角色 |
| date | date | 否 | 申报、发布或参与时间 |
| status | enum | 否 | planned / ongoing / completed |
| evidence | string | 否 | 来源或附件索引 |

### 2.5 TrainingCandidate 硕博联合培养候选

| 字段 | 类型 | 必填 | 说明 | 敏感级别 |
|---|---|---:|---|---|
| id | string/int | 是 | 候选记录 ID | 低 |
| candidate_name | string | 是 | 候选人姓名；样例需脱敏 | 高 |
| school | string | 否 | 学校或培养单位 | 中 |
| major | string | 否 | 专业方向 | 中 |
| advisor_or_expert_id | string/int | 否 | 关联专家 | 中 |
| research_topic | string | 否 | 研究主题 | 中 |
| communication_status | string | 否 | 沟通状态 | 中 |

## 3. 数据质量规则

| 规则 | 说明 |
|---|---|
| 必填检查 | 专家姓名、数据来源、更新时间、状态必须存在 |
| 重复候选 | 姓名、单位、研究方向、联系方式等综合判断，不自动合并 |
| 来源追踪 | 每条导入或补全数据必须记录来源文件或来源链接 |
| 缺省识别 | 缺失单位、方向、标签、维护人等字段需进入待补全清单 |
| 人工确认 | 自动生成的标签、摘要、补全字段默认 pending_review |

## 4. 现有数据源字段映射

### 4.1 专家智库资源台账.csv（主数据源）

347 行，19 个有效字段（剔除 31 个空名列）。

| 台账字段 | 映射目标字段 | 备注 |
|---|---|---|
| 姓名 | Expert.name | 必填；221 行缺失，需优先补全 |
| 学校/公司 | Expert.organization | 222 行缺失 |
| 职级/职务 | Expert.title | 227 行缺失 |
| 学院/部门 | Expert.department | 236 行缺失 |
| 行业（可多个） | Tag (industry) | 204 行缺失 |
| 社会兼职 | Expert.social_positions | 258 行缺失 |
| 人才称号与荣誉 | Expert.honors | 266 行缺失 |
| 研究领域/所属行业 | Expert.research_domain | 242 行缺失 |
| 研究方向/重点方向 | Expert.research_direction | 247 行缺失 |
| 代表项目 | ProjectOutcome | 277 行缺失 |
| 语料供给/语料需求 | Expert.data_supply_demand | 339 行缺失，几乎全空 |
| 拟合作/申报课题方向 | ProjectOutcome (planned) | 344 行缺失，几乎全空 |
| 现有合作 | ProjectOutcome (ongoing) | 329 行缺失 |
| 现有人力：老师人数 | Expert.teacher_count | 全员缺失 |
| 现有人力：学生人数 | Expert.student_count | 346 行缺失 |
| 是否有意愿参与标注项目 | Expert.annotation_willingness | 346 行缺失 |
| 是否有意愿提供驻场 | Expert.onsite_willingness | 全员缺失 |
| 其他风险点 | Expert.risk_notes | 全员缺失 |

数据质量：347 行中有 201 行完全重复（57.9%），需去重处理。

### 4.2 硕博联合培养候选名单2026.xlsx（补充数据源）

**Sheet 1「硕博沟通更新（候选）」**：173 行，15 列

| 字段 | 映射目标 | 备注 |
|---|---|---|
| 姓名 | → Expert.name | 关联键 |
| 行业 | → Tag (industry) | 补充领域标签 |
| 职级/职务 | → Expert.title | 补充/校验 |
| 学校/公司 | → Expert.organization | 补充/校验 |
| 学院/部门 | → Expert.department | 补充/校验 |
| 推荐理由 | → CommunicationRecord | 可作为沟通备注 |
| 卡点问题 | → CommunicationRecord | 沟通卡点 |
| 研究领域/所属行业 | → Expert.research_domain | 补充/校验 |
| 拟合作课题方向 | → ProjectOutcome | 合作计划 |
| 合作意愿 | → Tag (cooperation) | 关键标签 |
| 实习天数 | → TrainingCandidate | 培养相关信息 |
| 论文发表 | → ProjectOutcome | 成果关联 |
| 生态支持 | → CommunicationRecord | 支持记录 |
| 学校是否上海卓越工程师培养联合体成员 | → Expert.extended_attrs | 补充属性 |

**Sheet 2「初选信息」**：199 行，24 列

核心字段：高校导师姓名、所属高校、所属学院、性别、出生日期、政治面貌、校内职务、职称、最高学历、最高学位、所属学科专业名称、指导学生最高学位层次、研究领域及代表性成果、近三年承担科研项目情况、入选人才项目名称、其他行业技术职称、国内外学术兼职、是否为离退休人员、其他简介、附件、推荐程度、推荐理由、进展。

→ 映射到 Expert 基础信息 + ProjectOutcome + 推荐/进展可映射为 CommunicationRecord。

**Sheet 3「科研项目校内导师数据」**：356 行，52 列，数据最完整。

核心字段：高校导师姓名、联系电话、邮件、所属高校、所属学院、二级课题名称、所属一级项目名称、项目密级、项目规模、课题周期、企业名称、行业/产业领域、意向联培高校名称、性别、国籍、民族、出生日期、职称、最高学历/学位、所属学科专业名称、研究领域及代表性成果、近三年承担科研项目情况、入选人才项目名称、学生、意向招生专业方向、课题介绍、关键词、联培经费、补贴、联培地址等。

→ 这是三个 sheet 中**数据结构最完整**的数据源，可作为硕博补充信息的主来源。
