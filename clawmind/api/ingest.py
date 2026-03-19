from fastapi import APIRouter
from clawmind.models import IngestRequest, IngestResponse
from clawmind.services import IngestService

router = APIRouter()
ingest_service = IngestService()


@router.post("/ingest", response_model=IngestResponse)
async def ingest(request: IngestRequest):
    """摄入文本，提取实体关系并更新知识图谱"""
    return await ingest_service.ingest(request.text, request.metadata)
