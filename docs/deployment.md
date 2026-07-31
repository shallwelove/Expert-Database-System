# 专家库系统 - 部署与运维指南

## 1. 部署环境

- **部署方式**: 本地单机
- **数据库**: SQLite（继续使用）
- **账号体系**: 独立账号
- **操作系统**: Windows 10/11

## 2. 目录结构

```
专家库系统开发/
├── CLAUDE.md                 # 项目约束
├── data/                     # 数据目录
│   ├── raw/                  # 原始数据（只读）
│   ├── processed/            # 清洗后数据
│   └── samples/              # 脱敏样例
├── docs/                     # 文档
│   ├── deployment.md         # 本文件
│   └── user-guide.md         # 用户指南
├── prototypes/
│   ├── backend/              # FastAPI 后端
│   │   ├── main.py           # 入口
│   │   ├── database.py       # 数据库配置
│   │   ├── models.py         # 数据模型
│   │   ├── routes.py         # 路由
│   │   ├── crud.py           # CRUD
│   │   ├── schemas.py        # 校验模型
│   │   └── expert_db.sqlite  # SQLite 数据库文件
│   └── frontend/             # React 前端
│       ├── src/              # 源码
│       ├── dist/             # 构建产物
│       └── package.json
├── scripts/                  # 脚本
│   ├── start_backend.bat     # 启动后端
│   ├── start_frontend.bat    # 启动前端
│   └── backup_db.bat         # 备份数据库
└── backups/                  # 备份目录
```

## 3. 启动服务

### 3.1 启动后端

双击 `scripts/start_backend.bat` 或命令行运行：

```bash
cd prototypes/backend
uvicorn main:app --host 127.0.0.1 --port 8765
```

后端地址: http://127.0.0.1:8765
API 文档: http://127.0.0.1:8765/docs

### 3.2 启动前端

双击 `scripts/start_frontend.bat` 或命令行运行：

```bash
cd prototypes/frontend
npm run dev
```

前端地址: http://127.0.0.1:5173

### 3.3 生产模式（前端构建后）

```bash
cd prototypes/frontend
npm run build
# 构建产物在 dist/ 目录，可用任意静态服务器托管
```

## 4. 数据库备份与恢复

### 4.1 备份

双击 `scripts/backup_db.bat` 或命令行：

```bash
copy prototypes\backend\expert_db.sqlite backups\expert_db_%date:~0,4%%date:~5,2%%date:~8,2%.sqlite
```

### 4.2 恢复

```bash
copy backups\expert_db_YYYYMMDD.sqlite prototypes\backend\expert_db.sqlite
```

## 5. 账号管理（一期暂缓）

一期不做复杂权限，所有用户可查看全部数据和执行全部操作。

后续如需增加账号体系：
- 在 `models.py` 增加 User 模型
- 在 `routes.py` 增加登录/注册接口
- 前端增加登录页面和权限控制

## 6. 常见问题

| 问题 | 解决方案 |
|---|---|
| 端口被占用 | 修改端口：`--port 8766` |
| 数据库锁定 | 关闭所有连接，重启后端 |
| 前端无法访问后端 | 检查 Vite 代理配置（`vite.config.js`） |
| 数据丢失 | 从 backups/ 目录恢复 |

## 7. 日志

- 后端日志：启动终端输出
- 操作日志：`audit_logs` 表（预留）

## 8. 版本记录

| 版本 | 日期 | 说明 |
|---|---|---|
| v0.1.0 | 2026-07-31 | 一期原型完成，含专家库、硕博联培、标签管理、数据质量 |
