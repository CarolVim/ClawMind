import logging
from typing import List, Tuple
from clawmind.models import Entity, Relation, QueryResult
from .graph_service import GraphService

logger = logging.getLogger(__name__)


class QueryService:
    """查询服务"""
    
    @staticmethod
    async def query(query: str, limit: int = 10) -> QueryResult:
        """查询相关实体和关系"""
        try:
            entities, relations = await GraphService.search_related(query, limit)
            
            # 生成可以直接拼进提示词的上下文文本
            context_text = QueryService._format_context(entities, relations)
            
            return QueryResult(
                entities=entities,
                relations=relations,
                context_text=context_text
            )
            
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return QueryResult(
                entities=[],
                relations=[],
                context_text=None
            )
    
    @staticmethod
    def _format_context(entities: List[Entity], relations: List[Relation]) -> str:
        """将图谱结果格式化为自然语言上下文，方便塞进提示词"""
        if not entities:
            return ""
        
        lines = ["### 相关知识图谱\n"]
        
        lines.append("**实体:**")
        for e in entities:
            lines.append(f"- {e.name} ({e.type})")
        
        if relations:
            lines.append("\n**关系:**")
            for r in relations:
                lines.append(f"- {r.source} → {r.relation} → {r.target}")
        
        return "\n".join(lines)
