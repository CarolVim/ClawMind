from fastapi import APIRouter
from clawmind.models import HealthResponse
from clawmind.core import Neo4jClient, RedisClient, settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    """健康检查"""
    neo4j_connected = await Neo4jClient.health_check()
    redis_connected = None
    
    if settings.enable_vector_search:
        redis_connected = RedisClient.health_check()
        all_connected = neo4j_connected and redis_connected
    else:
        all_connected = neo4j_connected
    
    status = "ok" if all_connected else "degraded"
    
    return HealthResponse(
        status=status,
        neo4j_connected=neo4j_connected,
        redis_connected=redis_connected
    )
