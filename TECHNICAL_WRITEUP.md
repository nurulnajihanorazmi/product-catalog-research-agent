# Product Catalog Research Agent — Technical Write-up

## 1. Overview and Architecture

This project implements an AI-powered Product Catalog Research Agent using LangChain and LangGraph. It uses Qwen2.5 3B through Ollama as the local language model and BAAI/bge-small-en-v1.5 for semantic embeddings.

The agent provides four tools: `search_products`, `get_product_details`, `add_to_shortlist`, and `get_shortlist`. Its LangGraph state maintains conversation messages, the selected product, and the user's shortlist. A custom reducer merges repeated shortlist entries by product ID and accumulates quantities.

## 2. Hybrid Search Design

The search engine combines semantic similarity and keyword matching to retrieve relevant products.

The scoring formula is:

**Final Score = (0.7 × Semantic Score) + (0.3 × Keyword Score) + Bonuses**

The bonuses are:
- Exact product-code match: 0.6
- Exact product-name match: 0.3
- Both semantic and keyword matches: 0.1

Query expansion is also implemented through predefined synonyms to map customer terminology to catalogue terminology. Examples include mapping "rust loosener" to "penetrating lubricant" and "wd-40".

The confidence threshold is set to 0.65. A selection margin of 0.10 is additionally required between the highest-ranked and second-ranked results before automatic selection occurs. Otherwise, the agent requests clarification.

This approach prioritises avoiding incorrect automatic selections, particularly when similar products have close scores. The trade-off is that some relevant searches may require additional user interaction.

## 3. Evaluation Results

The hybrid search was evaluated using the 20 fixed queries provided in `eval/queries.json`.

| Evaluation | Correct | Top-1 Accuracy |
|---|---:|---:|
| Keyword baseline | 10/20 | 50% |
| Tuned hybrid search | 20/20 | 100% |

The hybrid approach improved top-1 accuracy from 50% to 100% on the supplied evaluation dataset.

Initial failures involved customer terminology and ambiguous product names, including rust loosener, disposable hand protection, fluorescent worker jacket, dynabolt, and TORQMAX. Synonym expansion and a product-code prioritisation adjustment improved retrieval results.

The final 100% result applies only to the supplied 20-query evaluation set. It does not establish general performance on unseen queries. Top-1 ranking accuracy is also distinct from automatic-selection precision and coverage.

## 4. Catalog Service Verification

The supplied `catalog/service.py` was treated as a third-party dependency and was not modified.

Inspection identified two behaviours:

1. The category filter in `search()` filters a local collection but subsequently performs index lookup without applying the filtered collection. Therefore, category filtering does not behave as expected.
2. `search_async()` uses `asyncio.sleep(0)` before calling the synchronous `search()` method. It provides an asynchronous interface but does not make the underlying search operation asynchronous.

The product lookup method `get_product()` was also verified to raise `ProductNotFound` when an invalid product ID is supplied.

These findings informed the decision to implement an independent hybrid search layer and explicit product lookup error handling.

## 5. Safeguards and Error Handling

Several safeguards were implemented:

- Product IDs are verified against the catalogue before shortlist insertion.
- Invalid quantities, including zero or negative values, are rejected.
- Explicit product ID lookups use the product details tool rather than semantic search.
- Ambiguous searches require user clarification.
- Product information is retrieved from the catalogue rather than fabricated by the language model.
- Shortlist quantities are merged using a custom state reducer.

Testing confirmed that adding 2 and then 3 units of product P-0055 produces one shortlist entry with 5 units and a total value of RM120.00. Invalid quantity and product-not-found scenarios were also tested.

## 6. Future Improvements

With additional development time, the search engine could be improved through a larger evaluation dataset, more comprehensive synonym coverage, confidence calibration, and more systematic testing of automatic-selection precision and coverage. A stronger local language model could also improve tool selection and clarification consistency.