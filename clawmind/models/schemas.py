from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class Entity(BaseModel):
    """实体"""
    name: str = Field(..., description="实体名称")
    type: str = Field(..., description="实体类型")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="额外元数据")


class Relation(BaseModel):
    """关系"""
    source: str = Field(..., description="源实体名称")
    target: str = Field(..., description="目标实体名称")
    relation: str = Field(..., description="关系类型")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="额外元数据")


class IngestRequest(BaseModel):
    """摄入请求"""
    text: str = Field(..., description="要摄入的原始文本")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="全局元数据，比如会话ID、时间等")


class IngestResponse(BaseModel):
    """摄入响应"""
    success: bool
    entities: int = 0
    relations: int = 0
    message: Optional[str] = None


class QueryRequest(BaseModel):
    """查询请求"""
    query: str = Field(..., description="查询文本")
    limit: Optional[int] = Field(default=10, description="返回最大结果数")


class QueryResult(BaseModel):
    """查询结果"""
    entities: List[Entity]
    relations: List[Relation]
    context_text: Optional[str] = Field(None, description="用于拼接到提示词的上下文文本")


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    neo4j_connected: bool
    redis_connected: Optional[bool] = None
    version: str = "0.1.0"
