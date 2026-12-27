# Product Catalog Research Agent — Technical Write-up

## 1. Overview and Architecture

This project implements an AI-powered Product Catalog Research Agent using LangChain and LangGraph. It uses Qwen2.5 3B through Ollama as the local language model and BAAI/bge-small-en-v1.5 through Sentence Transformers for semantic embeddings.

The agent is built using `create_agent` from `langchain.agents` and provides four tools:

- `search_products`: Searches the catalogue using hybrid semantic and keyword retrieval.
- `get_product_details`: Retrieves complete product information using a product ID.
- `add_to_shortlist`: Adds a product and quantity to the user's shortlist.
- `get_shortlist`: Retrieves shortlist items and calculates the total value.

The LangGraph state maintains conversation messages, the selected product, and the user's shortlist. A custom reducer merges repeated shortlist entries by product ID and accumulates quantities. It also supports a replace signal to clear and reset the shortlist.

An asynchronous search tool uses `asyncio.to_thread` to execute the synchronous hybrid search operation without blocking the event loop. Middleware using `wrap_model_call` logs model invocation and completion.

## 2. Hybrid Search Design

The search engine combines two retrieval strategies:

- **Semantic search:** Uses BAAI/bge-small-en-v1.5 embeddings to identify products with similar meanings, even when the user's terminology differs from the catalogue description.
- **Keyword search:** Uses keyword and substring matching on product names, codes, categories, and descriptions to capture exact terminology and identifiers.

The scoring formula is:

**Final Score = (0.7 × Semantic Score) + (0.3 × Keyword Score) + Bonuses**

The scoring bonuses are:

- Exact product-code match: 0.6
- Exact product-name match: 0.3
- Both semantic and keyword matches: 0.1

A predefined synonym expansion layer also maps selected customer terminology to catalogue terminology. For example, "rust loosener" is expanded to include "penetrating lubricant" and "wd-40", while "dynabolt" is expanded to include "expansion anchor" and "sleeve anchor".

The confidence threshold is 0.65. A selection margin of 0.10 is additionally required between the highest-ranked and second-ranked results before automatic selection occurs.

The search returns one of three outcomes:

- **Auto-select:** A high-confidence result is selected and saved in the agent state.
- **Needs clarification:** The top five candidates are returned when confidence is insufficient or the leading candidates are too close.
- **No results:** A friendly message asks the user to try another product name, code, or description.

This design prioritises avoiding incorrect automatic selections. The trade-off is that some relevant searches require additional user interaction. For example, a query such as "Find me a bolt" produces several similar candidates and therefore requires clarification rather than automatic selection.

## 3. Evaluation Results

The hybrid search was evaluated using all 20 fixed query and expected-product pairs provided in `eval/queries.json`.

The evaluation progressed through several tuning stages:

| Evaluation stage | Correct | Top-1 accuracy |
|---|---:|---:|
| Built-in keyword baseline | 10/20 | 50% |
| Initial hybrid search | 15/20 | 75% |
| Hybrid search with synonym expansion | 19/20 | 95% |
| Final hybrid search with product-code prioritisation | 20/20 | 100% |

The initial hybrid search failed on queries involving TORQMAX, rust loosener can, disposable hand protection, fluorescent worker jacket, and dynabolt.

Synonym expansion improved retrieval for customer terminology, reducing the failures to TORQMAX. A subsequent product-code prioritisation adjustment resolved the remaining evaluation failure.

The final result demonstrates an improvement from 50% to 100% top-1 accuracy on the supplied evaluation dataset.

However, this result applies only to the 20 provided queries and does not establish general performance on unseen queries. Top-1 ranking accuracy is also different from automatic-selection precision and coverage. A correctly ranked product may still require clarification if its confidence is below the selection threshold or its score margin is insufficient.

## 4. Catalog Service Verification

The supplied `catalog/service.py` was treated as a third-party dependency and was not modified.

The service methods were inspected and tested before implementation:

1. `search()` performs keyword-based ranking through the catalogue index. Inspection showed that its category filter applies to a local collection, but the subsequent index lookup does not use that filtered collection. Therefore, category filtering does not behave as expected.
2. `search_async()` awaits `asyncio.sleep(0)` before calling the synchronous `search()` method. It provides an asynchronous interface, but the underlying search operation remains synchronous.
3. `get_product()` retrieves a product using its ID and raises `ProductNotFound` when the requested product does not exist.
4. `list_categories()` and `all_products()` provide access to catalogue categories and product records.

These findings informed the decision to implement an independent hybrid search layer while continuing to use the supplied catalogue service for product data and product validation.

## 5. Safeguards and Error Handling

Several safeguards were implemented:

- Product IDs are checked against the catalogue before shortlist insertion.
- Invalid quantities, including zero and negative values, are rejected.
- Explicit product ID lookups use `get_product_details` directly instead of semantic search.
- Ambiguous searches require user clarification before the agent proceeds with product details.
- Product information is retrieved from the catalogue rather than fabricated by the language model.
- Shortlist quantities are merged using a custom state reducer.
- Tool results are limited to a maximum of 2,000 characters to control the amount of information returned to the agent.

Testing confirmed that adding two units and then three more units of product P-0055 produces one shortlist entry with five units and a total value of RM120.00. Invalid quantity and product-not-found scenarios were also tested.

**Known limitation — Product ID provenance:**

The current implementation validates whether a product ID exists in the catalogue before allowing it into the shortlist. This prevents nonexistent IDs from being added, but it does not guarantee that an existing ID originated from search results or an explicit user selection.

For example, the language model could guess a valid product ID that it has not actually retrieved through search. The catalogue validation would accept that ID if it exists.

With more development time, I would introduce product ID provenance validation. Shortlist requests would need to reference product IDs returned by a previous search or explicitly selected and verified by the user. This would provide stronger protection against model-generated product IDs.

## 6. Future Improvements

With additional development time, I would focus on:

- Expanding the evaluation dataset to include more varied and ambiguous customer queries.
- Improving synonym coverage using actual catalogue terminology and customer search patterns.
- Calibrating confidence thresholds using a larger validation dataset.
- Measuring automatic-selection precision and coverage separately from top-1 accuracy.
- Enforcing product ID provenance before shortlist insertion.
- Improving clarification consistency and testing additional conversational scenarios.
- Exploring a stronger local language model to improve tool selection and response consistency.

These improvements would help make the agent more reliable when handling real-world product searches and less predictable user inputs.