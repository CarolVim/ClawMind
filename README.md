# ClawMind v2

> 可插拔的实时知识图谱引擎，为 AI Agent 提供长期记忆能力。

## 核心特性

- **实时性**: 对话结束 → 3秒内完成图谱更新
- **可插拔**: 零侵入集成 OpenClaw / LangChain / 任何 Agent 框架
- **可扩展**: 单节点支撑 10万节点，水平扩展至百万级
- **小模型友好**: 支持 API 大模型，也支持蒸馏后本地小模型部署

## 快速开始

```bash
docker-compose up -d
```

服务启动后访问 `http://localhost:8000/docs` 查看 API 文档。

## API 端点

- `POST /ingest` - 摄入文本，提取实体关系并更新图谱
- `POST /query` - 语义查询，返回相关实体和关系
- `GET /health` - 健康检查

## 架构

```
clawmind/
├── api/            # FastAPI 路由
├── core/           # 核心配置、日志、数据库连接
├── models/         # 数据模型
├── services/       # 业务服务（NER抽取、图谱操作）
├── providers/      # LLM 提供商（openai, local, etc.）
└── docker-compose.yml
```

## License

MIT
