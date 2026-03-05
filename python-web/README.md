# python-web

FastAPI + SQLAlchemy + Celery 的后端示例项目。

## 环境准备

```bash
conda create -n python-web python=3.11.9
conda activate python-web
pip install -r requirements.txt
```

## 启动

1. 启动 API 服务（项目根目录执行）

```bash
uvicorn main:app --reload --port 8000
```

2. 启动导出 Worker（可选）

```bash
python -m app.worker.export_worker
```

## 项目结构（已更新）

```text
python-web/
├── alembic/                # 数据库迁移
├── app/                    # 后端主代码（见 app/README.md）
│   ├── api/                # 兼容层（转发到 controllers）
│   ├── controllers/        # 控制器层（路由）
│   ├── core/               # 配置
│   ├── models/             # ORM 模型
│   ├── schemas/            # 请求/响应类型
│   ├── server/             # server 抽象（create_app 等）
│   ├── tasks/              # Celery 任务
│   └── worker/             # Worker 进程代码
├── docs/
├── exports/
├── frontend/
├── main.py                 # FastAPI 入口（app = create_app()）
├── requirements.txt
└── docker-compose.yml
```

详细后端分层说明请看：`app/README.md`。
