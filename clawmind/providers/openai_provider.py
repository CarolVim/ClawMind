import json
import logging
from typing import List, Tuple
from openai import AsyncOpenAI
from clawmind.models import Entity, Relation
from clawmind.core.config import settings
from .base import NERProvider

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """你是一个专业的实体关系抽取工具。
请从给定的文本中提取所有实体和它们之间的关系。

实体类型可以是：
- person: 人物
- organization: 组织/公司
- project: 项目
- product: 产品
- concept: 概念/技术
- event: 事件
- location: 地点
- document: 文档
- other: 其他

关系类型请根据文本内容自然确定，比如：
- is_a: 是一种
- part_of: 是一部分
- developed_by: 由...开发
- related_to: 相关
- depends_on: 依赖
- created_by: 由...创建

输出必须是严格的JSON格式，包含entities和relations两个数组：
{
  "entities": [
    {"name": "实体名称", "type": "实体类型", "metadata": {}}
  ],
  "relations": [
    {"source": "源实体名", "target": "目标实体名", "relation": "关系类型", "metadata": {}}
  ]
}

如果没有实体或关系，返回空数组即可。不要输出任何额外内容。"""


class OpenAINERProvider(NERProvider):
    """基于 OpenAI 的实体关系抽取"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
    
    async def extract(self, text: str) -> Tuple[List[Entity], List[Relation]]:
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"文本: {text}"}
                ],
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if not content:
                logger.warning("OpenAI returned empty content")
                return [], []
            
            data = json.loads(content)
            
            entities = [Entity(**e) for e in data.get("entities", [])]
            relations = [Relation(**r) for r in data.get("relations", [])]
            
            logger.info(f"Extracted {len(entities)} entities, {len(relations)} relations")
            return entities, relations
            
        except Exception as e:
            logger.error(f"OpenAI NER extraction failed: {e}")
            return [], []
