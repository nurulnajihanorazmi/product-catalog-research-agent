# AI Product Catalog Research Agent

An AI-powered product catalog research agent built with **LangChain, LangGraph, and hybrid search**. The agent helps users find products, retrieve product details, and manage a shortlist through natural-language conversations.

## Features

- **Hybrid product search:** Combines semantic similarity and keyword matching.
- **Product clarification:** Presents candidate products when search results are ambiguous.
- **Product details:** Retrieves verified product information from the catalog.
- **Shortlist management:** Adds products, merges duplicate quantities, and calculates totals.
- **Conversation state:** Maintains selected products and shortlist data across turns.
- **Error handling:** Handles invalid product IDs and invalid quantities.
- **Asynchronous search tool:** Uses `asyncio.to_thread` to run search work without blocking the event loop.

## Technology Stack

- Python 3.12
- LangChain 1.0.4
- LangGraph 1.0.3
- Ollama with Qwen2.5 3B
- Sentence Transformers
- BAAI/bge-small-en-v1.5 embeddings

## Project Structure

```text
product-catalog-research-agent/
├── catalog/
│   ├── __init__.py
│   └── service.py
├── data/
│   └── products.json
├── demo/
│   ├── 01_ambiguous_product_search.md
│   ├── 02_shortlist_management.md
│   └── 03_error_handling.md
├── eval/
│   └── queries.json
├── src/
│   ├── services/
│   │   ├── __init__.py
│   │   └── search.py
│   ├── __init__.py
│   ├── agent.py
│   ├── state.py
│   └── tools.py
├── evaluate_search.py
├── requirements.txt
├── README.md
├── TECHNICAL_WRITEUP.md
└── test_*.py
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/nurulnajihanorazmi/product-catalog-research-agent.git
cd product-catalog-research-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Install Ollama from https://ollama.com/.

Pull the model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running before starting the agent.

### 5. Run the agent

```bash
python test_agent.py
```

## Agent Tools

The agent uses four tools:

| Tool | Description |
|---|---|
| `search_products` | Searches the catalog using hybrid search and identifies whether to select or clarify. |
| `get_product_details` | Retrieves complete details for a product using its ID. |
| `add_to_shortlist` | Adds a product and quantity to the shortlist. |
| `get_shortlist` | Retrieves shortlist items, quantities, and total value. |

## Hybrid Search Methodology

The search implementation combines semantic similarity and keyword matching.

- Semantic similarity weight: 0.7
- Keyword matching weight: 0.3
- Exact product code bonus: 0.6
- Exact product name bonus: 0.3
- Both-match bonus: 0.1

The search uses a confidence threshold of 0.65 and a selection margin of 0.10.

High-confidence results can be selected automatically. When confidence or the difference between leading candidates is insufficient, the agent requests clarification instead.

A synonym expansion layer improves retrieval for selected catalog terminology.

## State Management

The agent uses a custom `AgentState` schema with:

- `messages`: Conversation history managed using LangGraph's `add_messages`.
- `selected_product`: The currently selected product.
- `shortlist`: Shortlisted products and quantities.

A custom reducer merges duplicate product IDs by adding their quantities.

## Evaluation

The hybrid search was evaluated using the 20 fixed queries in `eval/queries.json`.

| Search approach | Top-1 accuracy |
|---|---:|
| Built-in keyword baseline | 50% (10/20) |
| Tuned hybrid search | 100% (20/20) |

The final result reflects performance on the provided evaluation set, not a guarantee of generalised accuracy.

## Catalog Service Findings

The supplied `catalog/service.py` was treated as a third-party backend and left unchanged.

During inspection, the following behaviours were identified:

- `get_product()` raises `ProductNotFound` for missing product IDs.
- `search_async()` wraps the synchronous