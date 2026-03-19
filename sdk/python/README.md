# clawmind-sdk-python

Python SDK for ClawMind - the pluggable real-time knowledge graph engine for AI Agents.

## Installation

```bash
pip install clawmind-sdk
```

Or from source:

```bash
git clone https://github.com/CarolVim/ClawMind.git
cd ClawMind/sdk/python
pip install -e .
```

## Usage

```python
import asyncio
from clawmind_sdk import ClawMindClient

async def main():
    async with ClawMindClient("http://localhost:8000") as client:
        # Check health
        healthy = await client.health()
        print(f"Healthy: {healthy}")
        
        # Ingest some text
        response = await client.ingest(
            text="ClawMind v2 is a pluggable real-time knowledge graph engine for AI Agents",
            metadata={"source": "readme"}
        )
        print(f"Ingested: {response.entities} entities, {response.relations} relations")
        
        # Query
        result = await client.query("ClawMind")
        print(f"Found {len(result.entities)} entities")
        print(result.context_text)

if __name__ == "__main__":
    asyncio.run(main())
```

## Integration with OpenClaw

In OpenClaw skill, you can use it like this:

```python
from clawmind_sdk import ClawMindClient

async def remember_message(text, conversation_id):
    client = ClawMindClient()
    await client.ingest(text, metadata={"conversation_id": conversation_id})

async def retrieve_context(query):
    client = ClawMindClient()
    result = await client.query(query)
    return result.context_text
```
