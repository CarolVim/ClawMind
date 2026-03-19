import logging
from typing import List, Tuple
from neo4j import AsyncSession
from clawmind.models import Entity, Relation
from clawmind.core import Neo4jClient

logger = logging.getLogger(__name__)


class GraphService:
    """知识图谱操作服务"""
    
    @staticmethod
    async def upsert_entity(entity: Entity, session: AsyncSession) -> None:
        """插入或更新实体"""
        query = """
        MERGE (e:Entity {name: $name, type: $type})
        SET e += $metadata
        """
        await session.run(query, {
            "name": entity.name,
            "type": entity.type,
            "metadata": entity.metadata or {}
        })
    
    @staticmethod
    async def upsert_relation(relation: Relation, session: AsyncSession) -> None:
        """插入或更新关系"""
        query = """
        MATCH (s:Entity {name: $source})
        MATCH (t:Entity {name: $target})
        MERGE (s)-[r:RELATION {type: $relation}]->(t)
        SET r += $metadata
        """
        await session.run(query, {
            "source": relation.source,
            "target": relation.target,
            "relation": relation.relation,
            "metadata": relation.metadata or {}
        })
    
    @staticmethod
    async def insert_all(entities: List[Entity], relations: List[Relation]) -> Tuple[int, int]:
        """批量插入所有实体和关系"""
        driver = await Neo4jClient.get_driver()
        
        async with driver.session() as session:
            tx = await session.begin_transaction()
            
            try:
                for entity in entities:
                    await GraphService.upsert_entity(entity, tx)
                
                for relation in relations:
                    await GraphService.upsert_relation(relation, tx)
                
                await tx.commit()
                logger.info(f"Inserted {len(entities)} entities, {len(relations)} relations")
                return len(entities), len(relations)
                
            except Exception as e:
                await tx.rollback()
                logger.error(f"Failed to insert into graph: {e}")
                raise e
    
    @staticmethod
    async def search_related(query: str, limit: int = 10) -> Tuple[List[Entity], List[Relation]]:
        """搜索与查询相关的实体和关系"""
        driver = await Neo4jClient.get_driver()
        
        # 简单模糊搜索，后续优化为向量搜索
        async with driver.session() as session:
            # 找到名称或类型匹配的实体，再扩展一度邻居
            cypher = """
            MATCH (e:Entity)
            WHERE toLower(e.name) CONTAINS toLower($query)
               OR toLower(e.type) CONTAINS toLower($query)
            CALL {
              WITH e
              MATCH (e)-[r]-(neigh)
              RETURN e as n, r as rel, neigh as nn
              UNION
              MATCH (e) WHERE EXISTS((e)-[r]-())
              RETURN e as n, null as rel, null as nn
              LIMIT 1
            }
            RETURN DISTINCT n, rel, nn
            LIMIT $limit
            """
            
            result = await session.run(cypher, {"query": query, "limit": limit})
            
            entities_map = {}
            relations = []
            
            async for record in result:
                n = record["n"]
                entities_map[n["name"]] = Entity(
                    name=n["name"],
                    type=n["type"],
                    metadata=n.get("metadata", {})
                )
                
                rel = record["rel"]
                nn = record["nn"]
                
                if rel and nn:
                    relations.append(Relation(
                        source=n["name"],
                        target=nn["name"],
                        relation=rel["type"],
                        metadata=rel.get("metadata", {})
                    ))
                    entities_map[nn["name"]] = Entity(
                        name=nn["name"],
                        type=nn["type"],
                        metadata=nn.get("metadata", {})
                    )
            
            return list(entities_map.values()), relations
