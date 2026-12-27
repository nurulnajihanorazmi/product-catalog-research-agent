
import asyncio
from src.agent import agent
from langchain_core.messages import HumanMessage

async def main():
    config = {
        "configurable": {
            "thread_id": "ambiguity-final-test"
        }
    }

    result = await agent.ainvoke(
        {"messages": [HumanMessage(content="Find me a bolt.")]},
        config=config
    )

    print("\n===== AGENT RESPONSE =====")
    print(result["messages"][-1].content)

asyncio.run(main())
