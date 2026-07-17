# TaskFlow 项目实战指南

## 1. 项目范围

TaskFlow 是一个任务管理后端：用户登录后创建项目、创建任务、更新任务状态、查看自己的统计数据。它专门用来串起 Python、FastAPI、PostgreSQL、JWT、Redis、测试和 Docker。

本项目不做前端、支付、文件上传、实时聊天和微服务拆分。先把一个单体服务做完整。

## 2. 数据模型

```text
User 1 ──── N Project 1 ──── N Task
```

| 实体 | 字段 | 规则 |
| --- | --- | --- |
| User | `id`、`username`、`email`、`password_hash`、`role`、`created_at` | `username`、`email` 唯一；角色为 `user/admin` |
| Project | `id`、`name`、`description`、`owner_id`、`created_at` | 只能由拥有者读取和修改 |
| Task | `id`、`title`、`description`、`status`、`priority`、`project_id`、`created_at`、`updated_at` | 状态仅允许 `todo/in_progress/done` |
| IdempotencyRecord | `id`、`key`、`user_id`、`response_body`、`created_at` | `(key, user_id)` 唯一 |

## 3. 接口清单

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| `GET` | `/health` | 返回服务状态 |
| `POST` | `/auth/register` | 注册；密码生成哈希后保存 |
| `POST` | `/auth/login` | 校验密码，返回 JWT |
| `GET` | `/auth/me` | 返回当前用户公开信息 |
| `POST` | `/projects` | 创建当前用户的项目 |
| `GET` | `/projects` | 获取当前用户的项目列表 |
| `GET` | `/projects/{project_id}` | 获取项目详情和任务数量 |
| `POST` | `/projects/{project_id}/tasks` | 创建任务；支持幂等键 |
| `GET` | `/tasks` | 按状态筛选、分页、排序 |
| `PATCH` | `/tasks/{task_id}` | 更新任务标题、描述、状态、优先级 |
| `DELETE` | `/tasks/{task_id}` | 删除任务 |
| `GET` | `/stats/tasks` | 返回任务统计，Redis 缓存 60 秒 |
| `POST` | `/tasks/{task_id}/notify` | 后台记录一条模拟通知 |
| `GET` | `/admin/users` | 管理员查看用户列表 |

## 4. 推荐目录

```text
taskflow-api/
├── app/
│   ├── main.py
│   ├── api/              # auth、projects、tasks、admin 路由
│   ├── core/             # config、security、logging
│   ├── db/               # session、ORM models
│   ├── schemas/          # 请求/响应 Pydantic 模型
│   ├── services/         # 业务规则
│   └── repositories/     # 数据库查询（第 10 天后加入）
├── alembic/
├── tests/
├── .env.example
├── Dockerfile
├── compose.yaml
└── README.md
```

职责约定：路由负责 HTTP；Service 负责业务判断；Repository 负责读写数据库；Schema 决定接口数据形状。开始时可少建一层，但不要把所有代码塞进 `main.py`。

## 5. 分阶段实现步骤

### 阶段 A：命令行原型（第 1～7 天）

1. 用字典定义任务：`id/title/done/created_at`。
2. 写新增、列表、完成、删除四个函数。
3. 将任务保存到 `tasks.json`。
4. 处理空标题、无效 ID、文件损坏。
5. 用模块拆分入口、业务、存储。

验收：重启程序后数据仍存在。

### 阶段 B：FastAPI + PostgreSQL（第 8～14 天）

1. 创建 `GET /health` 和内存版任务 CRUD。
2. 用 Pydantic 定义创建、更新、输出三种任务模型。
3. 接入 PostgreSQL，创建 User、Project、Task ORM 模型。
4. 使用 Alembic 生成并执行首次迁移。
5. 完成项目 CRUD 和任务 CRUD。
6. 给任务列表添加 `page`、`page_size`、`status`、`sort` 参数。

验收：服务重启后数据还在，`/docs` 可以完整操作项目与任务。

### 阶段 C：认证、缓存与测试（第 15～21 天）

1. 注册：校验输入，保存密码哈希。
2. 登录：验证密码，生成带过期时间的 JWT。
3. 写 `get_current_user`；所有项目和任务查询都限定当前用户。
4. 通过 `require_admin` 保护管理员接口。
5. 用 Redis 缓存 `/stats/tasks`；任务变更后删除缓存。
6. 为创建任务增加 `Idempotency-Key`；同用户、同 Key 只能创建一次。
7. 用 pytest 覆盖注册、登录、越权、重复提交和缓存失效。

验收：用户 A 无法查看用户 B 的资源；全量测试通过。

### 阶段 D：交付（第 22～30 天）

1. 用 `BackgroundTasks` 实现模拟通知；有余力再升级 Celery。
2. 使用中间件生成 Request ID，写入请求和异常日志。
3. 为 API 编写 Dockerfile。
4. 使用 Compose 同时启动 API、PostgreSQL、Redis。
5. 写 `.env.example`、README、迁移和备份恢复说明。
6. 在干净环境按 README 启动并走通完整流程。

验收：一条 Compose 命令启动，打开 `/docs` 可以完成演示。

## 6. 关键案例

### 案例一：资源归属校验

用户 A 创建项目和任务。用户 B 即使知道任务 ID，带着自己的 Token 请求 `PATCH /tasks/{id}` 也必须失败。实现时查询任务要同时限定“任务所属项目的 owner 是当前用户”，而不是只凭任务 ID 查询。

### 案例二：幂等创建

客户端因网络超时连续发送两次创建任务请求，两个请求头都携带：

```http
Idempotency-Key: 43b64c35-3f1d-4ece-a0c5-fb7086a38b4a
```

第一次请求创建任务并保存响应；第二次请求直接返回第一次的任务，数据库中仍只有一条记录。

### 案例三：缓存失效

用户第一次请求 `/stats/tasks`：从 PostgreSQL 统计并写入 Redis。第二次请求：直接返回 Redis。用户将任务从 `todo` 改成 `done`：删除该用户的统计缓存。下一次查询：重新统计并写入缓存。

## 7. 最终验收脚本

1. 用 Compose 启动服务，调用 `/health`。
2. 注册并登录用户 A，创建项目和两条任务。
3. 以用户 A 的 Token 查询和更新任务。
4. 注册用户 B，验证无法访问用户 A 的任务。
5. 重复使用同一个幂等键创建任务，验证只创建一条。
6. 查询统计、更新任务、再次查询统计，验证缓存失效。
7. 触发通知，依据 Request ID 查看日志。
8. 执行 `pytest`。

通过以上八步，即可作为项目作品演示。

