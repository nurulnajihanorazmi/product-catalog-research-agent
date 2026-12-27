
import asyncio
import json
from typing import Annotated, Any

from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from catalog.service import CatalogService, ProductNotFound
from src.services.search import HybridSearch


# Maximum length allowed for tool results.
MAX_TOOL_RESULT_CHARS = 2000


def limit_tool_result(message: str) -> str:
    """Keep tool results within the 2,000-character limit."""
    if len(message) <= MAX_TOOL_RESULT_CHARS:
        return message

    suffix = "\n[Truncated]"
    return message[:MAX_TOOL_RESULT_CHARS - len(suffix)] + suffix


# Initialize the catalogue and search engine.
catalog = CatalogService()
products = catalog.all_products()
search_engine = HybridSearch(products)


@tool
async def search_products(
    query: str,
    state: Annotated[dict, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """
    Search the product catalogue using semantic and keyword search.

    Automatically select a product when confidence is high.
    Otherwise, ask the user to clarify.
    """

    result = await asyncio.to_thread(
        search_engine.search,
        query=query,
        top_k=5,
        confidence_threshold=0.65,
        selection_margin=0.10,
    )

    status = result["status"]
    results = result["results"]

    # High-confidence result: automatically select the product.
    if status == "auto_select":
        selected = results[0]

        message = (
            f"Product automatically selected: "
            f"{selected['name']} "
            f"({selected['product_id']})."
        )

        return Command(
            update={
                "selected_product": selected,
                "messages": [
                    ToolMessage(
                        content=limit_tool_result(message),
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    # Ambiguous result: return candidates for clarification.
    if status == "needs_clarification":
        candidates = "\n".join(
            f"- {item['name']} "
            f"(ID: {item['product_id']}, "
            f"Code: {item['code']})"
            for item in results
        )

        message = (
            f"I found several possible matches for '{query}'. "
            f"Please choose one:\n{candidates}"
        )

        return Command(
            update={
                "selected_product": None,
                "messages": [
                    ToolMessage(
                        content=limit_tool_result(message),
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    # No matching products found.
    message = (
        f"No matching products were found for '{query}'. "
        "Please try another product name, code, or description."
    )

    return Command(
        update={
            "selected_product": None,
            "messages": [
                ToolMessage(
                    content=limit_tool_result(message),
                    tool_call_id=tool_call_id,
                )
            ],
        }
    )


@tool
def get_product_details(
    product_id: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """
    Retrieve complete product details using its product ID.
    Save the verified product as the selected product.
    """

    try:
        product = catalog.get_product(product_id)

        message = json.dumps({
            "status": "success",
            "product": product,
        })

        return Command(
            update={
                "selected_product": product,
                "messages": [
                    ToolMessage(
                        content=limit_tool_result(message),
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    except ProductNotFound:
        message = (
            f"Product '{product_id}' was not found "
            "in the catalogue."
        )

        return Command(
            update={
                "messages": [
                    ToolMessage(
                        content=limit_tool_result(message),
                        tool_call_id=tool_call_id,
                    )
                ]
            }
        )


@tool
def add_to_shortlist(
    product_id: str,
    quantity: int,
    state: Annotated[dict, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """
    Add a product to the user's shortlist with a specified quantity.

    Use this tool when the user wants to save a product.
    """

    # Validate the requested quantity.
    if quantity <= 0:
        message = "Error: Quantity must be greater than zero."

        return Command(
            update={
                "messages": [
                    ToolMessage(
                        content=limit_tool_result(message),
                        tool_call_id=tool_call_id,
                    )
                ]
            }
        )

    # Verify that the product exists.
    try:
        product = catalog.get_product(product_id)

    except ProductNotFound:
        message = (
            f"Error: Product '{product_id}' was not found."
        )

        return Command(
            update={
                "messages": [
                    ToolMessage(
                        content=limit_tool_result(message),
                        tool_call_id=tool_call_id,
                    )
                ]
            }
        )

    # Prepare the shortlist item.
    item = {
        "product_id": product_id,
        "name": product["name"],
        "quantity": quantity,
        "unit_price": product["price"],
        "currency": product["currency"],
        "uom": product["uom"],
    }

    message = (
        f"Added {quantity} x {product['name']} to shortlist."
    )

    return Command(
        update={
            "shortlist": [item],
            "messages": [
                ToolMessage(
                    content=limit_tool_result(message),
                    tool_call_id=tool_call_id,
                )
            ],
        }
    )


@tool
def get_shortlist(
    state: Annotated[dict, InjectedState],
) -> str:
    """
    Retrieve the current shortlist and calculate its total value.
    """

    shortlist = state.get("shortlist") or []

    # Return an empty-shortlist response.
    if not shortlist:
        result = {
            "status": "empty",
            "message": "Your shortlist is currently empty.",
        }

        return limit_tool_result(json.dumps(result))

    # Calculate the total shortlist value.
    total = sum(
        item["unit_price"] * item["quantity"]
        for item in shortlist
    )

    result = {
        "status": "success",
        "items": shortlist,
        "total_items": sum(
            item["quantity"] for item in shortlist
        ),
        "total_price": round(total, 2),
        "currency": "MYR",
    }

    return limit_tool_result(json.dumps(result))
