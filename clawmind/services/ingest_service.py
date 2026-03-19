import logging
from typing import Tuple
from clawmind.models import Entity, Relation, IngestResponse
from clawmind.providers import NERProvider, get_ner_provider
from .graph_service import GraphService

logger = logging.getLogger(__name__)


class IngestService:
    """摄入服务：抽取 + 存储"""
    
    def __init__(self):
        self.ner_provider: NERProvider = get_ner_provider()
    
    async def ingest(self, text: str, metadata: dict = None) -> IngestResponse:
        """摄入文本，提取实体关系，存入图谱"""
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
