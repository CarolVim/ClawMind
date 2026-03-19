import logging
from typing import List, Tuple, Set
from clawmind.models import Entity, Relation, QueryResult
from clawmind.core import settings
from .graph_service import GraphService
from .vector_service import VectorService

logger = logging.getLogger(__name__)


class QueryService:
    """查询服务，支持混合搜索（关键词图谱查询 + 向量语义搜索）"""
    
    def __init__(self):
        self.vector_service = VectorService() if settings.enable_vector_search else None
    
    async def query(self, query: str, limit: int = 10) -> QueryResult:
        """查询相关实体和关系
        - 关键词搜索找到直接匹配的实体
        - 向量搜索找到语义相似的实体
        - 合并结果去重
        """
        try:
            # 1. 关键词图谱搜索
            keyword_entities, keyword_relations = await GraphService.search_related(query, limit)
            entity_names: Set[str] = {e.name for e in keyword_entities}
            
            # 2. 如果启用了向量搜索，添加语义相似的实体
            if self.vector_service and settings.enable_vector_search:
                vector_entity_names = await self.vector_service.search_similar(query, limit)
                # 添加新找到的实体
                for name in vector_entity_names:
                    if name not in entity_names:
                        entity_names.add(name)
            
            # 3. 重新获取所有找到的实体及其关系
            if len(entity_names) > len(keyword_entities):
                # 向量找到了额外的实体，重新从图谱获取
                entities, relations = await self._get_entities_by_names(list(entity_names))
            else:
                entities, relations = keyword_entities, keyword_relations
            
            # 生成可以直接拼进提示词的上下文文本
            context_text = self._format_context(entities, relations)
            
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
    async def _get_entities_by_names(names: List[str]) -> Tuple[List[Entity], List[Relation]]:
        """根据实体名称列表获取完整信息"""
        from clawmind.core import Neo4jClient
        driver = await Neo4jClient.get_driver()
        
        entities = []
        relations = []
        
        async with driver.session() as session:
            # 获取所有实体
            for name in names:
                cypher = """
                MATCH (e:Entity {name: $name})
                RETURN e
                """
                result = await session.run(cypher, {"name": name})
                record = await result.single()
                if record:
                    n = record["e"]
                    entities.append(Entity(
                        name=n["name"],
                        type=n["type"],
                        metadata=n.get("metadata", {})
                    ))
            
            # 获取这些实体之间的关系
            if len(entities) > 1:
                names_list = names
                cypher = """
                MATCH (s:Entity)-[r:RELATION]->(t:Entity)
                WHERE s.name IN $names AND t.name IN $names
                RETURN s, r, t
                """
                result = await session.run(cypher, {"names": names_list})
                async for record in result:
                    s = record["s"]
                    r = record["r"]
                    t = record["t"]
                    relations.append(Relation(
                        source=s["name"],
                        target=t["name"],
                        relation=r["type"],
                        metadata=r.get("metadata", {})
                    ))
        
        return entities, relations
    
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
