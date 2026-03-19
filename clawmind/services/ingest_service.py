import logging
from typing import Tuple
from clawmind.models import Entity, Relation, IngestResponse
from clawmind.providers import NERProvider, get_ner_provider
from clawmind.core import settings
from .graph_service import GraphService
from .vector_service import VectorService

logger = logging.getLogger(__name__)


class IngestService:
    """摄入服务：抽取 + 存储 + 向量索引"""
    
    def __init__(self):
        self.ner_provider: NERProvider = get_ner_provider()
        self.vector_service = VectorService() if settings.enable_vector_search else None
    
    async def ingest(self, text: str, metadata: dict = None) -> IngestResponse:
        """摄入文本，提取实体关系，存入图谱，如果启用了向量搜索则存储向量"""
        try:
            # 1. 实体关系抽取
            entities, relations = await self.ner_provider.extract(text)
            
            if metadata:
                # 给每个实体加上全局元数据
                for entity in entities:
                    if entity.metadata is None:
                        entity.metadata = {}
                    entity.metadata.update(metadata)
            
            # 2. 存入图谱
            entity_count, relation_count = await GraphService.insert_all(entities, relations)
            
            # 3. 如果启用了向量搜索，存储每个实体的向量
            if self.vector_service and settings.enable_vector_search:
                for entity in entities:
                    # 用实体名称 + 类型作为文本生成嵌入
                    entity_text = f"{entity.name} {entity.type}"
                    await self.vector_service.store_entity_embedding(entity.name, entity_text)
            
            return IngestResponse(
                success=True,
                entities=entity_count,
                relations=relation_count,
                message=f"Successfully ingested {entity_count} entities, {relation_count} relations"
            )
            
        except Exception as e:
            logger.error(f"Ingest failed: {e}")
            return IngestResponse(
                success=False,
                entities=0,
                relations=0,
                message=str(e)
            )
