# 创建环境
conda create -n python-web python=3.11.9

# 激活环境
conda activate python-web

## 安装
python -m pip install "fastapi[standard]"

## 生成依赖
pip freeze > requirements.txt

## 查看版本
pip show fastapi

## 运行
uvicorn main:app --reload --port=8000

## 运行export
nodemon --exec python -m app.worker.export_worker
python -m app.worker.export_worker

## 项目结构
```
python-web/          # 项目根目录
├── app/                     # 应用主目录
│   ├── __init__.py
│   ├── main.py              # 应用入口点，创建 FastAPI 实例，注册路由和中间件 [citation:1]
│   ├── core/                 # 核心模块
│   │   ├── config.py         # 配置管理，通常使用 Pydantic Settings [citation:1]
│   │   ├── security.py       # 安全相关，如认证、密码哈希 [citation:3]
│   │   └── dependencies.py   # 全局共享的依赖 [citation:1]
│   │
│   ├── api/                  # API 路由层
│   │   └── v1/               # API 版本控制 [citation:1]
│   │       ├── __init__.py
│   │       └── endpoints/     # 按功能模块划分的端点
│   │           ├── users.py   # 用户相关接口
│   │           ├── items.py   # 商品相关接口
│   │           └── ...        # 其他功能模块
│   │
│   ├── models/               # 数据库模型 (SQLAlchemy 等) [citation:3]
│   │   ├── user.py
│   │   └── item.py
│   │
│   ├── schemas/              # Pydantic 模型，用于请求/响应验证和序列化 [citation:3]
│   │   ├── user.py
│   │   └── item.py
│   │
│   ├── services/             # 业务逻辑层 [citation:1]
│   │   ├── user_service.py
│   │   └── item_service.py
│   │
│   ├── repositories/         # (可选) 数据访问层，隔离数据库操作 [citation:1]
│   │   ├── user_repo.py
│   │   └── item_repo.py
│   │
│   └── utils/                 # 工具函数、第三方客户端封装等
│       ├── email.py
│       └── http_client.py
│
├── tests/                    # 所有测试代码 [citation:1][citation:3]
│   ├── conftest.py
│   ├── test_api/
│   └── test_services/
│
├── alembic/                   # (如果用 Alembic 管理数据库迁移)
│   └── versions/
│
├── .env                       # 环境变量文件 [citation:3]
├── .gitignore
├── requirements/              # 按环境划分的依赖文件
│   ├── base.txt               # 通用依赖
│   ├── dev.txt                # 开发依赖
│   └── prod.txt               # 生产依赖 [citation:5]
├── pyproject.toml             # (推荐) 项目元数据和构建配置 [citation:8]
├── Dockerfile                 # (推荐) 容器化部署配置文件 [citation:2][citation:9]
└── README.md
```