import json

from catalog.service import CatalogService
from src.services.search import HybridSearch


# 1. Load the product catalog
catalog = CatalogService()
products = catalog.all_products()

print(f"Products loaded: {len(products)}")

# 2. Initialize the hybrid search engine
search_engine = HybridSearch(products)

# 3. Load the official evaluation queries
with open("eval/queries.json", "r", encoding="utf-8") as file:
    evaluation_queries = json.load(file)

# 4. Evaluate every query
correct = 0
failed_queries = []

for item in evaluation_queries:
    query = item["query"]
    expected_id = item["expected_id"]

    result = search_engine.search(query)

    # Get the highest-ranked product
    if result["results"]:
        predicted_id = result["results"][0]["product_id"]
    else:
        predicted_id = None

    is_correct = predicted_id == expected_id

    if is_correct:
        correct += 1
    else:
        failed_queries.append({
            "query": query,
            "expected": expected_id,
            "predicted": predicted_id,
        })

    print(
        f"{'PASS' if is_correct else 'FAIL'} | "
        f"{query} | "
        f"Expected: {expected_id} | "
        f"Predicted: {predicted_id}"
    )

# 5. Calculate top-1 accuracy
total = len(evaluation_queries)
accuracy = (correct / total) * 100 if total else 0

print("\n" + "=" * 65)
print("BASELINE EVALUATION RESULTS")
print("=" * 65)

print(f"Total queries : {total}")
print(f"Correct       : {correct}")
print(f"Incorrect     : {total - correct}")
print(f"Top-1 accuracy: {accuracy:.2f}%")

# 6. Display failed queries
print("\nFAILED QUERIES:")

if failed_queries:
    for failure in failed_queries:
        print(
            f"- {failure['query']} | "
            f"Expected: {failure['expected']} | "
            f"Predicted: {failure['predicted']}"
        )
else:
    print("No failed queries!")