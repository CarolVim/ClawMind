import httpx
from typing import Optional, List, Dict, Any
from .models import IngestResponse, QueryResult


class ClawMindClient:
    """ClawMind HTTP API 客户端"""
    
    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        timeout: int = 30
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def health(self) -> bool:
        """健康检查"""
        response = await self.client.get(f"{self.base_url}/health")
        response.raise_for_status()
        data = response.json()
        return data.get("status") == "ok"
    
    async def ingest(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> IngestResponse:
        """摄入文本到知识图谱"""
        payload = {
            "text": text,
            "metadata": metadata or {}
        }
        response = await self.client.post(
            f"{self.base_url}/ingest",
            json=payload
        )
        response.raise_for_status()
        return IngestResponse(**response.json())
    
    async def query(
        self,
        query: str,
        limit: int = 10
    ) -> QueryResult:
        """查询相关知识"""
        payload = {
            "query": query,
            "limit": limit
        }
        response = await self.client.post(
            f"{self.base_url}/query",
            json=payload
        )
        response.raise_for_status()
        return QueryResult(**response.json())
    
    async def close(self):
        """关闭客户端"""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc, tb):
        await self.close()
