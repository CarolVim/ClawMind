import logging
import json
from typing import List, Optional
import numpy as np
from openai import AsyncOpenAI
from clawmind.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """基于 OpenAI 的文本嵌入服务"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_embedding_model
    
    async def embed_text(self, text: str) -> np.ndarray:
        """生成单个文本的 embedding"""
        response = await self.client.embeddings.create(
            model=self.model,
            input=text
        )
        embedding = response.data[0].embedding
        return np.array(embedding, dtype=np.float32)
    
    async def embed_texts(self, texts: List[str]) -> List[np.ndarray]:
        """批量生成 embedding"""
        response = await self.client.embeddings.create(
            model=self.model,
            input=texts
        )
        return [np.array(d.embedding, dtype=np.float32) for d in response.data]
