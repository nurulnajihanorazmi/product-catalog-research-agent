from typing import Annotated, Any, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


def add_shortlist_items(
    existing: Optional[list[dict[str, Any]]],
    incoming: Optional[list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Merge shortlist items and add quantities for duplicate products."""

    current = existing or []
    new_items = incoming or []

    # Check whether the incoming update requests a reset.
    if any(item.get("replace") is True for item in new_items):
        return [
            item for item in new_items
            if item.get("replace") is not True
        ]

    # Copy existing items so we don't modify the original state.
    merged = [item.copy() for item in current]

    for new_item in new_items:
        product_id = new_item["product_id"]
        quantity = new_item["quantity"]

        # Find out whether this product is already in the shortlist.
        existing_item = next(
            (item for item in merged
             if item["product_id"] == product_id),
            None
        )

        if existing_item:
            existing_item["quantity"] += quantity
        else:
            merged.append(new_item.copy())

    return merged


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    selected_product: Optional[dict[str, Any]]
    shortlist: Annotated[
        Optional[list[dict[str, Any]]],
        add_shortlist_items
    ]