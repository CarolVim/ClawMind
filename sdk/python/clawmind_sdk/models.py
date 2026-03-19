from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class Entity(BaseModel):
    name: str
    type: str
    metadata: Optional[Dict[str, Any]] = {}


class Relation(BaseModel):
    source: str
    target: str
    relation: str
    metadata: Optional[Dict[str, Any]] = {}


class IngestResponse(BaseModel):
    success: bool
    entities: int = 0
    relations: int = 0
    message: Optional[str] = None


class QueryResult(BaseModel):
    entities: List[Entity]
    relations: List[Relation]
    context_text: Optional[str] = None
