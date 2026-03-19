"""
OpenClaw 集成示例
====================

展示如何在 OpenClaw Skill 中使用 ClawMind 作为长期记忆。

使用方式：
1. 启动 ClawMind 服务（docker-compose up）
2. 配置 CLAMIND_BASE_URL 环境变量
3. 在对话结束后调用 remember() 存储对话内容
4. 在生成回复前调用 retrieve_context() 获取相关记忆
"""

import os
import asyncio
from typing import Optional
from clawmind_sdk import ClawMindClient


CLAWMIND_BASE_URL = os.environ.get("CLAWMIND_BASE_URL", "http://localhost:8000")


class ClawMindMemory:
    """ClawMind 长期记忆集成 for OpenClaw"""
    
    def __init__(self, base_url: str = CLAWMIND_BASE_URL):
        self.base_url = base_url
    
    async def remember(
        self,
        text: str,
        conversation_id: str,
        metadata: dict = None
    ) -> bool:
        """记住一段文本（对话内容或知识）"""
        async with ClawMindClient(self.base_url) as client:
            meta = metadata or {}
            meta["conversation_id"] = conversation_id
            response = await client.ingest(text, meta)
            return response.success
    
    async def retrieve(
        self,
        query: str,
        limit: int = 10
    ) -> Optional[str]:
        """检索与查询相关的记忆上下文"""
        async with ClawMindClient(self.base_url) as client:
            result = await client.query(query, limit)
            return result.context_text


# 示例使用
async def demo():
    memory = ClawMindMemory()
    
    # 检查服务是否健康
    async with ClawMindClient() as client:
        if not await client.health():
            print("ClawMind service is not healthy")
            return
    
    # 记住一些内容
    success = await memory.remember(
        text="Boss 要求 ClawMind 节省 token，使用知识图谱给 AI Agent 提供长期记忆",
        conversation_id="demo-001"
    )
    print(f"Remember success: {success}")
    
    # 检索相关内容
    context = await memory.retrieve("token 节省")
    print("\nRetrieved context:")
    print(context)


if __name__ == "__main__":
    asyncio.run(demo())
