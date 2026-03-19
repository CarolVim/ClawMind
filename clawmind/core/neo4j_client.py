from neo4j import AsyncGraphDatabase, AsyncDriver
from typing import Optional
from .config import settings
import logging

logger = logging.getLogger(__name__)


class Neo4jClient:
    _driver: Optional[AsyncDriver] = None
    
    @classmethod
    async def get_driver(cls) -> AsyncDriver:
        if cls._driver is None:
            cls._driver = AsyncGraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password)
            )
            await cls._driver.verify_connectivity()
            logger.info("Neo4j connected successfully")
        return cls._driver
    
    @classmethod
    async def close(cls) -> None:
        if cls._driver is not None:
            await cls._driver.close()
            cls._driver = None
            logger.info("Neo4j connection closed")
    
    @classmethod
    async def health_check(cls) -> bool:
        try:
            driver = await cls.get_driver()
            await driver.verify_connectivity()
            return True
        except Exception as e:
            logger.error(f"Neo4j health check failed: {e}")
            return False
