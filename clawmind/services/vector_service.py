import logging
import json
from typing import List, Tuple, Optional
import numpy as np
import redis
from clawmind.core import settings, RedisClient
from .embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


class VectorService:
    """向量搜索服务，基于 Redis Vector"""
    
    def __init__(self):
        self.redis = RedisClient.get_client()
        self.embedding_service = EmbeddingService()
        self.dimension = 1536  # text-embedding-3-small is 1536 dim
        self.index_key = "clawmind:embeddings"
    
    async def store_entity_embedding(
        self,
        entity_name: str,
        entity_text: str
    ) -> bool:
        """存储实体的向量嵌入"""
        if self.redis is None or not settings.enable_vector_search:
            return False
        
        try:
            embedding = await self.embedding_service.embed_text(entity_text)
            # 使用 Redis JSON 存储向量
            # key: clawmind:entity:{entity_name}
            # value: embedding
            key = f"clawmind:entity:{entity_name}"
            self.redis.set(key, json.dumps(embedding.tolist()))
            
            # 添加到搜索索引
            if hasattr(self.redis, "vectorsearch"):
                # Redis 还是用简单 KNN 搜索，后续升级到 RedisVL
                pass
            
            logger.debug(f"Stored embedding for entity: {entity_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store embedding: {e}")
            return False
    
    async def search_similar(
        self,
        query: str,
        limit: int = 10
    ) -> List[str]:
        """搜索与查询最相似的实体名称"""
        if self.redis is None or not settings.enable_vector_search:
            return []
        
        try:
            query_embedding = await self.embedding_service.embed_text(query)
            
            # 简单暴力搜索：遍历所有实体计算余弦相似度
            # 生产环境应该用 Redis Vector Search 或者其他向量库
            all_entities = self.redis.keys("clawmind:entity:*")
            scores = []
            
            for key in all_entities:
                entity_name = key.decode().split(":")[-1]
                emb_json = self.redis.get(key)
                if not emb_json:
                    continue
                
                entity_emb = np.array(json.loads(emb_json), dtype=np.float32)
                # 余弦相似度
                similarity = self._cosine_sim(query_embedding, entity_emb)
                scores.append((similarity, entity_name))
            
            # 排序取 top k
            scores.sort(reverse=True, key=lambda x: x[0])
            top_names = [name for _, name in scores[:limit]]
            
            logger.info(f"Vector search found {len(top_names)} similar entities")
            return top_names
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    @staticmethod
    def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
        """计算余弦相似度"""
        dot = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        return dot / (norm_a * norm_b)
