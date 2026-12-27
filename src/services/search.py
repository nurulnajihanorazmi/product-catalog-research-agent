
import re
from typing import Any

from sentence_transformers import SentenceTransformer


# Map customer terminology to catalogue terminology.
PRODUCT_SYNONYMS = {
    "rust loosener": ["penetrating lubricant", "wd-40"],
    "disposable hand protection": ["nitrile gloves"],
    "fluorescent worker jacket": ["high visibility vest"],
    "dynabolt": ["expansion anchor", "sleeve anchor"],
}


class HybridSearch:
    def __init__(
        self,
        products: list[dict[str, Any]],
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3,
        exact_match_bonus: float = 0.3,
        both_match_bonus: float = 0.1,
    ):
        self.products = products
        self.semantic_weight = semantic_weight
        self.keyword_weight = keyword_weight
        self.exact_match_bonus = exact_match_bonus
        self.both_match_bonus = both_match_bonus

        # Load the semantic embedding model.
        self.model = SentenceTransformer(
            "BAAI/bge-small-en-v1.5"
        )

        # Prepare searchable text for every product.
        self.product_texts = [
            self._build_search_text(product)
            for product in products
        ]

        # Generate and normalize product embeddings.
        self.embeddings = self.model.encode(
            self.product_texts,
            normalize_embeddings=True,
        )

    def _build_search_text(
        self,
        product: dict[str, Any],
    ) -> str:
        """Build searchable text from product fields."""

        return " ".join([
            str(product.get("code", "")),
            str(product.get("name", "")),
            str(product.get("category", "")),
            str(product.get("description", "")),
        ])

    def _expand_query(self, query: str) -> str:
        """Expand customer terminology with catalogue terminology."""

        query_lower = query.lower()
        expanded_terms = [query]

        for phrase, synonyms in PRODUCT_SYNONYMS.items():
            if phrase in query_lower:
                expanded_terms.extend(synonyms)

        return " ".join(expanded_terms)

    def _keyword_score(
        self,
        query: str,
        product: dict[str, Any],
    ) -> float:
        """Calculate keyword matching score."""

        query_normalized = query.lower().strip()

        fields = [
            str(product.get("code", "")).lower(),
            str(product.get("name", "")).lower(),
            str(product.get("category", "")).lower(),
            str(product.get("description", "")).lower(),
        ]

        if not query_normalized:
            return 0.0

        # Exact substring match.
        if any(
            query_normalized in field
            for field in fields
        ):
            return 1.0

        # Calculate partial keyword overlap.
        query_terms = set(
            re.findall(r"\w+", query_normalized)
        )

        if not query_terms:
            return 0.0

        product_terms = set(
            re.findall(r"\w+", " ".join(fields))
        )

        matched_terms = query_terms.intersection(
            product_terms
        )

        return len(matched_terms) / len(query_terms)

    def search(
        self,
        query: str,
        top_k: int = 5,
        confidence_threshold: float = 0.65,
        selection_margin: float = 0.10,
    ) -> dict[str, Any]:
        """
        Search the catalogue using semantic and keyword matching.

        Automatically selects a product only when:
        1. Its score reaches the confidence threshold.
        2. Its score is sufficiently higher than the second result.

        Otherwise, clarification is required.
        """

        # Expand the user's query using known synonyms.
        expanded_query = self._expand_query(query)

        # Generate the query embedding.
        query_embedding = self.model.encode(
            [expanded_query],
            normalize_embeddings=True,
        )[0]

        # Calculate semantic similarity against all products.
        semantic_scores = self.embeddings @ query_embedding

        results = []

        # Calculate a combined score for every product.
        for index, product in enumerate(self.products):

            semantic_score = max(
                0.0,
                float(semantic_scores[index]),
            )

            keyword_score = self._keyword_score(
                expanded_query,
                product,
            )

            score = (
                self.semantic_weight * semantic_score
                + self.keyword_weight * keyword_score
            )

            query_normalized = query.lower().strip()

            code = str(
                product.get("code", "")
            ).lower()

            name = str(
                product.get("name", "")
            ).lower()

            # Give exact product-code matches higher priority.
            if query_normalized == code:
                score += self.exact_match_bonus + 0.3

            elif query_normalized == name:
                score += self.exact_match_bonus

            # Bonus when both semantic and keyword matching succeed.
            if semantic_score > 0 and keyword_score > 0:
                score += self.both_match_bonus

            results.append({
                "product_id": product["id"],
                "name": product["name"],
                "code": product["code"],
                "score": round(score, 4),
                "semantic_score": round(
                    semantic_score,
                    4,
                ),
                "keyword_score": round(
                    keyword_score,
                    4,
                ),
            })

        # Rank products from highest to lowest score.
        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        top_results = results[:top_k]

        # Handle searches with no results.
        if not top_results:
            return {
                "status": "no_results",
                "results": [],
            }

        # Compare the highest-ranked result with the second result.
        top_score = top_results[0]["score"]

        second_score = (
            top_results[1]["score"]
            if len(top_results) > 1
            else 0.0
        )

        score_difference = top_score - second_score

        # Automatically select only when confidence and margin pass.
        if (
            top_score >= confidence_threshold
            and score_difference >= selection_margin
        ):
            return {
                "status": "auto_select",
                "results": top_results[:1],
            }

        # Ask the user to clarify when results are too similar
        # or the top result does not meet the confidence threshold.
        return {
            "status": "needs_clarification",
            "results": top_results,
        }