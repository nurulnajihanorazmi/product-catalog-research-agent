from catalog.service import CatalogService
from src.services.search import HybridSearch


# Step 1: Initialize the catalog service
catalog = CatalogService()

# Step 2: Retrieve all products
products = catalog.all_products()

print(f"Products loaded: {len(products)}")

# Step 3: Initialize hybrid search
search_engine = HybridSearch(products)

# Step 4: Prepare test queries
test_queries = [
    "hex bolt m12 50",
    "FST-HB-M12X50",
    "heavy duty galvanised hex bolt m12",
    "wd40",
]

# Step 5: Run the searches
for query in test_queries:
    print("\n" + "=" * 60)
    print(f"QUERY: {query}")

    result = search_engine.search(query)

    print(f"STATUS: {result['status']}")

    for item in result["results"]:
        print(
            f"Product: {item['product_id']} | "
            f"{item['name']} | "
            f"Score: {item['score']}"
        )