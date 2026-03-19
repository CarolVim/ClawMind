from fastapi import APIRouter
from clawmind.models import QueryRequest, QueryResult
from clawmind.services import QueryService

router = APIRouter()
query_service = QueryService()


@router.post("/query", response_model=QueryResult)
async def query(request: QueryRequest):
    """语义查询，返回相关实体和关系"""
    return await query_service.query(request.query, request.limit)
