# API 设计草案

## 1. 设计原则

- MVP 阶段以 REST API 为主
- 接口命名围绕业务实体，保持简单可读
- 所有写操作预留 created_by、updated_by、source 字段
- 涉及敏感数据的接口必须考虑权限和日志

## 2. 专家接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /experts | 查询专家列表，支持关键词和筛选 |
| POST | /experts | 新增专家 |
| GET | /experts/{expert_id} | 查看专家详情 |
| PUT | /experts/{expert_id} | 更新专家信息 |
| GET | /experts/{expert_id}/timeline | 查看专家沟通和合作时间线 |

## 3. 标签接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /tags | 查询标签列表 |
| POST | /tags | 新增标签 |
| POST | /experts/{expert_id}/tags | 给专家绑定标签 |
| DELETE | /experts/{expert_id}/tags/{tag_id} | 移除专家标签 |

## 4. 沟通记录接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /experts/{expert_id}/communications | 查询专家沟通记录 |
| POST | /experts/{expert_id}/communications | 新增沟通记录 |
| PUT | /communications/{record_id} | 更新沟通记录 |

## 5. 项目成果接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /experts/{expert_id}/outcomes | 查询专家关联成果 |
| POST | /experts/{expert_id}/outcomes | 新增项目/论文/专利/活动成果 |
| PUT | /outcomes/{outcome_id} | 更新成果记录 |

## 6. 数据导入与质量接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | /imports/experts | 导入专家清洗数据 |
| GET | /data-quality/experts | 查看专家数据质量报告 |
| GET | /data-quality/duplicates | 查看重复候选清单 |
| GET | /exports/experts | 导出授权范围内专家数据 |

## 7. 权限接口

MVP 阶段可先用简化角色模拟，后续再接入正式账号体系。

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /me | 当前用户信息和角色 |
| GET | /audit-logs | 查看操作日志，管理员可用 |

## 8. 待补充

- 请求/响应 JSON Schema
- 错误码规范
- 分页、排序、筛选参数
- 字段级权限规则
