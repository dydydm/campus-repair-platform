# 校园维修服务平台

校园维修服务平台第一阶段实现。当前完成整体前后端框架和规格说明第一部分
“用户与权限管理”（01-01 ~ 01-08），其余模块已预留菜单、路由和占位页。

第一次运行项目，或需要演示操作步骤，可以先看 [使用攻略](使用攻略.md)。

## 技术栈

- 后端：Python 3.12、FastAPI、SQLAlchemy 2、PyMySQL、PyJWT、bcrypt
- 前端：Vue 3、Vite、Vue Router、Pinia、Element Plus、Axios
- 数据库：MySQL 8.0

后端采用分层结构：`routers` 负责接口，`services` 负责业务，`models` 负责数据表，
`schemas` 负责请求与响应模型，`deps` 负责 JWT 会话校验和角色权限校验。

## 目录结构

```text
campus-repair-platform/
├─ 使用攻略.md                从零启动与页面操作说明
├─ backend/
│  ├─ app/
│  │  ├─ main.py              FastAPI 入口、异常处理、静态页面挂载
│  │  ├─ config.py            配置（数据库、JWT、种子数据）
│  │  ├─ database.py          数据库连接与会话
│  │  ├─ models.py            用户、菜单、角色菜单、会话、操作日志
│  │  ├─ schemas.py           请求 / 响应模型
│  │  ├─ security.py          密码哈希与 JWT
│  │  ├─ deps.py              当前用户、管理员权限依赖
│  │  ├─ seed.py              菜单与演示账号初始化
│  │  ├─ routers/             认证、个人中心、账号管理、元数据接口
│  │  └─ services/            认证、用户、账号管理、菜单服务
│  ├─ requirements.txt
│  └─ .env.example
├─ frontend/
│  ├─ src/views/              登录、注册、工作台、账号管理、个人中心、修改密码
│  ├─ src/layouts/            整体后台布局与角色菜单
│  ├─ src/components/         登录注册品牌壳组件
│  ├─ src/router/             路由与访问守卫
│  ├─ src/stores/             登录态
│  └─ scripts/                本地开发辅助脚本
└─ scripts/                   Windows 启动辅助脚本
```

## 快速开始

### 环境要求

- Python 3.12+
- Node.js 20.19+（Vite 7 的要求）
- MySQL 8.0

### 1. 准备 MySQL

准备一个可用的 MySQL 8.0 实例，并确保账号具备建库权限。后端启动时会自动创建数据库
`campus_repair` 和数据表，并写入角色菜单与演示账号（受 `SEED_DEMO` 控制）。

进入 `backend` 目录，复制配置模板并修改连接信息：

```powershell
cd backend
Copy-Item .env.example .env
```

Linux / macOS 使用 `cp .env.example .env`。示例配置连接 `127.0.0.1:3307`，
请按实际 MySQL 地址、端口、账号和密码修改 `backend/.env`。

### 2. 启动后端

在项目根目录创建虚拟环境、安装依赖：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8090
```

后端地址：<http://127.0.0.1:8090>  
接口文档：<http://127.0.0.1:8090/docs>

Windows 环境也可以在创建虚拟环境和安装依赖后直接运行
`.\scripts\start-backend.ps1`。

### 3. 启动前端

另开一个终端：

```powershell
cd frontend
npm install
npm run dev
```

前端开发地址：<http://127.0.0.1:5173>。Vite 会将 `/api` 代理到
`http://127.0.0.1:8090`。

### 4. 单端口运行（可选）

```powershell
cd frontend
npm run build
```

重新启动后端后，访问 <http://127.0.0.1:8090> 即可直接打开构建后的前端页面。

## 演示账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 管理员 | `admin01` | `admin123` |
| 维修人员 | `worker01` | `worker123` |
| 学生 | `student01` | `student123` |

这些账号只在 `SEED_DEMO=true` 时写入，用于本地演示。公开部署前请修改演示账号密码、
JWT 密钥，并将 `SEED_DEMO` 设为 `false`。

## 已实现功能

| 模块编号 | 功能 | 接口 |
| --- | --- | --- |
| 01-01 | 账号注册（学生／维修人员） | `POST /api/auth/register` |
| 01-02 | 管理员新增账号 | `POST /api/admin/users` |
| 01-03 | 登录并返回令牌、角色与菜单 | `POST /api/auth/login` |
| 01-04 | 修改本人姓名与联系方式 | `PUT /api/users/me` |
| 01-05 | 修改本人密码并清除全部会话 | `PUT /api/users/me/password` |
| 01-06 | 禁用账号 | `PATCH /api/admin/users/{id}/disable` |
| 01-07 | 启用账号 | `PATCH /api/admin/users/{id}/enable` |
| 01-08 | 调整角色 | `PATCH /api/admin/users/{id}/role` |

为了支持页面和审计展示，另外提供：

- `GET /api/admin/users`：账号列表（管理员）；
- `GET /api/admin/logs`：最近操作日志（管理员）；
- `GET /api/auth/me`：刷新当前用户、角色和菜单；
- `POST /api/auth/logout`：退出当前会话；
- `GET /api/meta/options`：角色、账号状态、技能标签枚举。

## 关键实现说明

- 密码使用 bcrypt 加盐哈希，数据库中不保存明文密码。
- 登录页只保留“注册新账号”入口（“新账号”为蓝色可点击文字）；进入注册页后选择学生或
  维修人员身份。维修人员需填写工号和技能标签，注册成功后状态为正常，可以直接登录。
- 访问令牌使用 HS256 JWT，有效期 120 分钟；JWT 中携带用户 ID、角色、会话编号和过期时间。
- 每次登录会在 `sys_session` 中创建会话。禁用账号、修改密码、退出登录会删除会话，
  因此旧令牌会立即失效。
- 各接口不接收客户端传入的“当前用户 ID”。当前用户从令牌解析，避免越权修改他人资料。
- 菜单权限由“角色—菜单”关联表决定；接口权限由依赖检查决定。角色调整后，
  后端每次请求都会读取数据库中的最新角色，因此接口权限立即生效，菜单会在下次加载时更新。
- 管理员的新增、禁用、启用、角色调整会写入 `sys_operation_log`，账号禁用时会保存操作备注。
- 账号被禁用后不能登录；启用后需要重新登录，不会恢复之前已清除的会话。

## 数据表

- `sys_user`：账号、密码哈希、学号 / 工号、联系方式、角色、技能标签、状态
- `sys_menu`：菜单名称、路由、图标、排序、是否已实现
- `sys_role_menu`：角色与菜单的多对多关联
- `sys_session`：登录会话及过期时间
- `sys_operation_log`：管理员操作日志

## 后续阶段

设备台账、报修与工单、维修知识库、统计报表、消息通知五个模块目前只有菜单入口，
点击后显示“规划中”占位页。下一阶段可以从设备台账（02-01 ~ 02-05）开始继续实现。
