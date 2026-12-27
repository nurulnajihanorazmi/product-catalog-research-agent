
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from src.state import AgentState
from src.tools import get_shortlist


builder = StateGraph(AgentState)

builder.add_node("tools", ToolNode([get_shortlist]))
builder.add_edge(START, "tools")
builder.add_edge("tools", END)

graph = builder.compile()


def run_get_shortlist(shortlist):
    return graph.invoke({
        "messages": [{
            "role": "assistant",
            "content": "",
            "tool_calls": [{
                "name": "get_shortlist",
                "args": {},
                "id": "call_get_1",
                "type": "tool_call",
            }],
        }],
        "selected_product": None,
        "shortlist": shortlist,
    })


# Test 1: Existing shortlist
sample_shortlist = [
    {
        "product_id": "P-0055",
        "name": "WD-40/400ML",
        "quantity": 5,
        "unit_price": 24.0,
        "currency": "MYR",
        "uom": "PCS",
    }
]

result = run_get_shortlist(sample_shortlist)

print("\nTEST 1 — Existing shortlist")
print("Tool response:", result["messages"][-1].content)


# Test 2: Empty shortlist
result_empty = run_get_shortlist([])

print("\nTEST 2 — Empty shortlist")
print("Tool response:", result_empty["messages"][-1].content)
