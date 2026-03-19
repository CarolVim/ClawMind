from fastapi import APIRouter
from clawmind.models import HealthResponse
from clawmind.core import Neo4jClient

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    """健康检查"""
    neo4j_connected = await Neo4jClient.health_check()
    status = "ok" if neo4j_connected else "degraded"
    
    return HealthResponse(
        status=status,
        neo4j_connected=neo4j_connected
    )
