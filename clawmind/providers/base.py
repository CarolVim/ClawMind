from abc import ABC, abstractmethod
from typing import List, Tuple
from clawmind.models import Entity, Relation


class NERProvider(ABC):
    """实体抽取提供者基类"""
    
    @abstractmethod
    async def extract(self, text: str) -> Tuple[List[Entity], List[Relation]]:
        """从文本中提取实体和关系"""
        pass
