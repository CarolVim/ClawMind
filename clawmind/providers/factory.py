from .base import NERProvider
from .openai_provider import OpenAINERProvider
from clawmind.core.config import settings


def get_ner_provider() -> NERProvider:
    """根据配置获取 NER 提供者"""
    provider = settings.ner_provider.lower()
    
    if provider == "openai":
        return OpenAINERProvider()
    else:
        raise ValueError(f"Unknown NER provider: {provider}")
