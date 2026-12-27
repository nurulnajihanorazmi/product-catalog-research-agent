
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langchain.agents.middleware import wrap_model_call

from src.state import AgentState
from src.tools import (
    search_products,
    get_product_details,
    add_to_shortlist,
    get_shortlist,
)

# Initialize the local language model.
model = ChatOllama(
    model="qwen2.5:3b",
    temperature=0,
)

# Register all four tools.
tools = [
    search_products,
    get_product_details,
    add_to_shortlist,
    get_shortlist,
]


SYSTEM_PROMPT = """
You are a Product Catalog Research Agent.

Your job is to help users search for products,
retrieve product details, and manage a shortlist.

RULES:

1. PRODUCT SEARCH
- Use search_products whenever a user asks to find a product.
- Never invent product IDs, product names, prices, or stock.
- Follow the search tool's status carefully.


2. CLARIFICATION
- If search_products returns needs_clarification,
  you MUST display the candidate products returned by the tool.
- Display ALL candidates, up to five, not just ask the user to select.
- For each candidate, reproduce its exact product ID and product name.
- Use this format:

  I found several possible products:

  1. P-0009 - Hex Bolt M16 x 80mm
  2. P-0003 - Hex Bolt M10 x 40mm
  3. P-0001 - Hex Bolt M12 x 50mm

  Which product would you like to select?
  Please reply with its product ID.

- The example above is only a format example.
  Always use the actual candidates returned by the tool.
- Never invent, modify, or omit candidate IDs or names.
- Do not invent an additional clarification question.
- Wait for the user to select a candidate.
- When the user selects a candidate, call
  get_product_details using that exact product ID.
- The get_product_details tool will save the verified
  product into selected_product.
- Never select a different candidate from the one
  chosen by the user.

3. PRODUCT DETAILS
- When the user provides a product ID and asks for its details,
  call get_product_details directly using that exact ID.
- Do not call search_products for an explicit product ID lookup.
- If the product ID does not exist, explain the not-found error.
- Never suggest unrelated products as substitutes for an invalid ID.
- Only report details returned by get_product_details.

4. SHORTLIST
- Use add_to_shortlist when a user wants to save a product.
- Only use product IDs verified by the catalogue.
- Ask for quantity if the user has not provided one.
- Use get_shortlist when the user wants to view their shortlist.
- Never claim an item was added unless the tool confirms it.

5. ERRORS
- Explain errors politely and clearly.
- Never fabricate successful operations.

6. RESPONSE STYLE
- Be concise, helpful, and professional.
- Display prices in MYR.
- Do not invent missing information.
"""



@wrap_model_call
async def log_model_call(request, handler):
    """Log each asynchronous model call."""
    print("\n[Middleware] Calling the language model...")

    response = await handler(request)

    print("[Middleware] Model call completed.")

    return response

# Create the Product Catalog Research Agent.
from langgraph.checkpoint.memory import InMemorySaver

checkpointer = InMemorySaver()

agent = create_agent(
    model=model,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    state_schema=AgentState,
    middleware=[log_model_call],
    checkpointer=checkpointer,
)

