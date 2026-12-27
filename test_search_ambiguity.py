
from catalog.service import CatalogService
from src.services.search import HybridSearch

catalog = CatalogService()
products = catalog.all_products()
search_engine = HybridSearch(products)

queries = [
    "Find me a bolt",
    "hex bolt m12 50",
    "TORQMAX",
]

for query in queries:
    print(f"\nQuery: {query}")

    result = search_engine.search(
        query=query,
        top_k=5,
        confidence_threshold=0.65,
        selection_margin=0.10,
    )

    print("Status:", result["status"])

    for item in result["results"]:
        print(
            item["product_id"],
            "|",
            item["name"],
            "| Score:",
            item["score"],
        )
