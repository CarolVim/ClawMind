import logging
from typing import Optional
import redis
from redis.exceptions import ConnectionError
from .config import settings

logger = logging.getLogger(__name__)


class RedisClient:
    _client: Optional[redis.Redis] = None
    
    @classmethod
    def get_client(cls) -> Optional[redis.Redis]:
        if not settings.enable_vector_search:
            return None
        
        if cls._client is None:
            if not settings.redis_url:
                logger.warning("Redis URL not configured, vector search disabled")
                return None
            
            try:
                cls._client = redis.from_url(settings.redis_url)
                cls._client.ping()
                logger.info("Redis connected successfully for vector search")
            except ConnectionError as e:
                logger.error(f"Failed to connect to Redis: {e}")
                cls._client = None
        
        return cls._client
    
    @classmethod
    def health_check(cls) -> bool:
        if not settings.enable_vector_search:
            return True
        
        client = cls.get_client()
        if client is None:
            return False
        
        try:
            client.ping()
            return True
        except Exception:
            return False
    
    @classmethod
    def close(cls) -> None:
        if cls._client is not None:
            cls._client.close()
            cls._client = None
