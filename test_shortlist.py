
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from src.state import AgentState
from src.tools import add_to_shortlist


# Create a test graph containing the shortlist tool.
builder = StateGraph(AgentState)

builder.add_node("tools", ToolNode([add_to_shortlist]))
builder.add_edge(START, "tools")
builder.add_edge("tools", END)

graph = builder.compile()


def run_add(product_id, quantity, messages, shortlist):
    """Run the shortlist tool through LangGraph."""

    return graph.invoke({
        "messages": messages,
        "selected_product": None,
        "shortlist": shortlist,
    })


def make_tool_call(product_id, quantity, call_id):
    """Create a simulated tool call."""

    return [{
        "role": "assistant",
        "content": "",
        "tool_calls": [{
            "name": "add_to_shortlist",
            "args": {
                "product_id": product_id,
                "quantity": quantity,
            },
            "id": call_id,
            "type": "tool_call",
        }],
    }]


# TEST 1: Add 2 units.
result1 = run_add(
    "P-0055",
    2,
    make_tool_call("P-0055", 2, "call_1"),
    [],
)

print("\nTEST 1 — Add first product")
print("Shortlist:", result1["shortlist"])


# TEST 2: Add another 3 units of the same product.
result2 = run_add(
    "P-0055",
    3,
    make_tool_call("P-0055", 3, "call_2"),
    result1["shortlist"],
)

print("\nTEST 2 — Merge duplicate product")
print("Shortlist:", result2["shortlist"])

assert result2["shortlist"][0]["quantity"] == 5
print("PASS: Quantity correctly merged to 5.")


# TEST 3: Reject invalid quantity.
result3 = run_add(
    "P-0055",
    0,
    make_tool_call("P-0055", 0, "call_3"),
    result2["shortlist"],
)

print("\nTEST 3 — Invalid quantity")
print("Shortlist:", result3["shortlist"])
print("Tool response:", result3["messages"][-1].content)

assert result3["shortlist"][0]["quantity"] == 5
print("PASS: Invalid quantity did not change the shortlist.")


# TEST 4: Verify total value.
total = sum(
    item["unit_price"] * item["quantity"]
    for item in result3["shortlist"]
)

print("\nTEST 4 — Total shortlist value")
print(f"Total quantity: 5")
print(f"Total value: RM{total:.2f}")

assert round(total, 2) == 120.00
print("PASS: Total value is RM120.00.")
