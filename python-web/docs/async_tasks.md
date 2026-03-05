# Celery 异步任务学习文档

本文档说明当前项目中基于 Celery 的异步任务能力：导出、导入、批处理的实现与使用方式。

## 1. 目标
- 将长耗时操作（导出、导入、批量更新）异步化
- 提供统一的任务提交与查询接口
- 支持进度上报与失败重试

## 2. 架构与组件
- Broker：RabbitMQ
- Result Backend：Redis
- Worker：Celery
- API：FastAPI
- 共享存储：`exports/` 目录（生产建议改为共享存储或对象存储）

## 3. 主要代码位置
- Celery 应用：`app/celery_app.py`
- 任务实现：
  - 导出：`app/tasks/export_tasks.py`
  - 导入/批处理：`app/tasks/import_tasks.py`
- 统一任务 API：`app/api/tasks.py`
- 业务导出 API：`app/api/export.py`

## 4. 任务流程
1. 前端调用任务提交接口
2. API 生成 `task_id`
3. Celery 将任务投递到队列
4. Worker 消费队列，执行任务
5. Worker 通过 `update_state` 上报进度
6. API 查询状态时读取 Celery backend
7. 导出成功后生成文件 `exports/{task_id}.xlsx`

## 5. 任务类型
### 5.1 导出任务
- 任务名：`export.base_info`
- 功能：导出 BaseInfo 到 Excel
- 产物：`exports/{task_id}.xlsx`

### 5.2 导入任务
- 任务名：`import.base_info`
- 功能：批量写入 BaseInfo
- 参数：`items`（BaseInfoCreate 列表）

### 5.3 批处理任务
- 任务名：`batch.update_age`
- 功能：批量更新年龄
- 参数：`age_delta`, `min_age`

## 6. 接口说明

### 6.1 提交任务
- `POST /tasks/submit`

导出：
```json
{
  "task_type": "export_base_info"
}
```

导入：
```json
{
  "task_type": "import_base_info",
  "payload": {
    "items": [
      {"name": "A", "age": 20, "birthday_time": 123456, "interest": "music"}
    ]
  }
}
```

批处理：
```json
{
  "task_type": "batch_update_age",
  "payload": {
    "age_delta": 1,
    "min_age": 18
  }
}
```

返回：
```json
{
  "task_id": "..."
}
```

### 6.2 查询状态
- `GET /tasks/status/{task_id}`

状态示例：
```json
{
  "task_id": "...",
  "ready": false,
  "status": "processing",
  "progress": 70
}
```

### 6.3 取消任务
- `POST /tasks/cancel/{task_id}`

返回：
```json
{
  "task_id": "...",
  "status": "revoked"
}
```

## 7. Worker 启动
```bash
celery -A app.celery_app worker -Q export --loglevel=info
```

## 8. 配置项
- `celery_broker_url`：可选，默认使用 `rabbitmq_url`
- `celery_result_backend`：默认 `redis://:redis123@192.168.10.104:32679/1`
- `celery_result_expires`：任务结果过期秒数
- `celery_default_queue`：默认 `export`
- `export_dir`：导出目录，默认 `exports`

## 9. 关键实现要点
- `apply_async(task_id=task_id)` 保证任务 ID 与业务 ID 一致
- `update_state(state="PROGRESS", meta={...})` 用于上报进度
- `task_acks_late=True` + `prefetch=1` 避免任务丢失
- `autoretry_for` + `retry_backoff` 实现自动重试

## 10. 风险与改进建议
- 共享存储：多实例部署需共享 `exports/`，建议使用对象存储
- 监控告警：建议接入 Flower 或 Prometheus
- 任务隔离：可按任务类型拆分队列，配置不同 worker
- 大批量导入：建议加速策略（批量写入、分片）

## 11. 快速排查
- `PENDING`：可能是 worker 未启动或队列没消费
- `FAILURE`：查看 worker 日志
- 导出文件不存在：确认共享存储或单机路径一致
