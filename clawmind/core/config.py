from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "clawmind123"
    
    # OpenAI
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-3.5-turbo"
    
    # NER Provider
    ner_provider: str = "openai"  # openai / local
    
    # Service
    debug: bool = True
    port: int = 8000
    
    class Config:
        env_file = ".env"


settings = Settings()
