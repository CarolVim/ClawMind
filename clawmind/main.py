import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager
from clawmind.core import settings, Neo4jClient
from clawmind.api import health_router, ingest_router, query_router

# 配置日志
logging.basicConfig(
    level=logging.INFO if settings.debug else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时连接 Neo4j
    await Neo4jClient.get_driver()
    yield
    # 关闭时断开连接
    await Neo4jClient.close()


app = FastAPI(
    title="ClawMind",
    description="可插拔的实时知识图谱引擎，为 AI Agent 提供长期记忆能力",
    version="0.1.0",
    lifespan=lifespan
)

# 注册路由
app.include_router(health_router, tags=["health"])
app.include_router(ingest_router, tags=["ingest"])
app.include_router(query_router, tags=["query"])


@app.get("/")
async def root():
    return {
        "name": "ClawMind",
        "version": "0.1.0",
        "description": "Pluggable real-time knowledge graph engine for AI Agents"
    }
