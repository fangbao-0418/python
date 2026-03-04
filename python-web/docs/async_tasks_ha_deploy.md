# Celery 异步任务部署与高可用实践

本文档覆盖 Celery 异步任务在生产环境的部署方式与高可用建议，适用于当前项目。

## 1. 目标
- 任务可靠投递与可重试
- Worker 水平扩展
- 任务状态可追踪
- 导出文件在多实例间可访问

## 2. 组件与职责
- FastAPI：提供任务提交与查询接口
- Celery Worker：执行异步任务
- RabbitMQ：消息队列（Broker）
- Redis：任务结果与状态（Backend）
- 共享存储：导出文件存储

## 3. 推荐部署拓扑
- API：N 副本 + 负载均衡
- Worker：N 副本（按任务类型拆队列）
- RabbitMQ：3 节点集群 + 持久化
- Redis：主从 + 哨兵 或 Redis Cluster
- 共享存储：NFS / CephFS / S3 兼容对象存储

## 4. 高可用设计要点
### 4.1 Broker
- RabbitMQ 使用 3 节点集群
- 队列声明 `durable=True`
- 生产者发送 `delivery_mode=PERSISTENT`
- 连接使用 `connect_robust`

### 4.2 Result Backend
- 使用 Redis 作为 Backend
- 建议部署主从 + 哨兵
- 设置 `celery_result_expires` 避免无限增长

### 4.3 Worker
- 多副本部署
- `task_acks_late=True` + `prefetch=1` 确保任务不丢
- 任务可重试：`autoretry_for` + `retry_backoff`
- 任务隔离：按队列拆分（如 `export`, `import`, `batch`）

### 4.4 共享存储
- 导出文件必须被所有 API 实例访问
- 优先推荐对象存储（S3/OSS/MinIO）
- 若使用本地目录，需要共享挂载

## 5. Docker/K8s 部署建议
### 5.1 Docker Compose（开发）
- 单机可通过 `docker-compose.yml` 启动 RabbitMQ + Redis

### 5.2 Kubernetes（生产）
- API：Deployment + HPA
- Worker：Deployment + HPA
- RabbitMQ：StatefulSet + PV
- Redis：StatefulSet 或托管服务
- 导出存储：PVC / 对象存储

## 6. 运行与扩展
### 6.1 启动 Worker
```bash
celery -A app.celery_app worker -Q export --loglevel=info
```

### 6.2 多队列 worker
```bash
celery -A app.celery_app worker -Q export,import,batch --loglevel=info
```

### 6.3 水平扩展
- 增加 worker 副本即可扩展
- 每种任务可按负载单独扩容

## 7. 监控与告警
- Flower：实时查看任务和 worker 状态
- Prometheus + Grafana：监控指标
- RabbitMQ 管理台：监控队列积压
- Redis 监控：内存与连接数

## 8. 典型故障与处理
- 任务 `PENDING`：检查 worker 是否启动，队列是否消费
- 任务 `FAILURE`：查看 worker 日志
- 导出文件找不到：检查共享存储挂载或对象存储权限
- 队列堆积：扩容 worker 或优化任务逻辑

## 9. 安全与资源控制
- RabbitMQ/Redis 配置密码（Redis 当前示例密码：`redis123`）
- API 与 Worker 独立权限
- 限制任务参数大小（避免一次导入过多数据）
- 任务并发控制，避免数据库压力过大

## 10. 后续优化方向
- 使用对象存储替代本地文件
- 增加任务超时和熔断机制
- 引入任务优先级队列
- 对大任务进行分片处理
