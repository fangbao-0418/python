# app 模块说明

`app` 是后端核心代码目录，按 `server / controllers / schemas / models / tasks` 分层组织。

## 目录结构

```text
app/
├── __init__.py
├── api/                    # 兼容层：转发到 controllers（保留旧导入路径）
├── celery_app.py           # Celery 应用初始化
├── controllers/            # 控制器层（路由与 HTTP 协议处理）
│   ├── order.py
│   ├── user.py
│   ├── export.py
│   └── tasks.py
├── core/                   # 核心配置
│   └── config.py
├── db.py                   # SQLAlchemy 异步引擎与会话
├── models/                 # 数据库模型
│   └── base_info.py
├── mq.py                   # MQ 相关封装
├── schemas/                # 请求/响应类型定义（Pydantic）
│   ├── common.py
│   ├── base_info.py
│   ├── order.py
│   ├── export.py
│   └── task.py
├── server/                 # Server 抽象（应用装配）
│   ├── app.py              # create_app
│   ├── router.py           # 路由注册
│   ├── middleware.py       # 中间件
│   ├── exceptions.py       # 异常处理
│   └── lifespan.py         # 生命周期
├── tasks/                  # 异步任务定义
│   ├── export_tasks.py
│   └── import_tasks.py
└── worker/                 # Worker 启动与状态存储
    ├── export_worker.py
    └── status_store.py
```

## 启动方式

在项目根目录 `python-web/` 下执行：

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 启动 API 服务

```bash
uvicorn main:app --reload --port 8000
```

3. 启动异步任务 Worker（可选）

```bash
python -m app.worker.export_worker
```

## 分层约定

- `server`：只负责应用创建、路由挂载、中间件和异常处理。
- `controllers`：只处理请求参数、调用业务逻辑、返回响应模型。
- `schemas`：统一放请求和响应类型，避免裸 `dict`。
- `models`：ORM 实体定义。
- `tasks/worker`：异步任务执行链路。
