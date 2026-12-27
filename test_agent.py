
import asyncio
from src.agent import agent


async def main():
    config = {
        "configurable": {
            "thread_id": "error-test-001"
        }
    }

    print("\n===== TEST: INVALID PRODUCT ID =====")

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Show me the details for product P-9999."
                }
            ],
            "selected_product": None,
            "shortlist": [],
        },
        config=config,
    )

    print("\nAGENT RESPONSE:")
    print(result["messages"][-1].content)

    print("\nFINAL STATE:")
    print("Selected product:", result.get("selected_product"))
    print("Shortlist:", result.get("shortlist"))


if __name__ == "__main__":
    asyncio.run(main())
