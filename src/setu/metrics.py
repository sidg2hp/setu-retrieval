"""Binary relevance ranking metrics, independently testable on tiny fixtures."""

import math


def score_ranking(ranked_ids: list[str], relevant_ids: set[str]) -> dict[str, float]:
    if not relevant_ids:
        raise ValueError("At least one relevant document is required")
    unique = list(dict.fromkeys(ranked_ids))
    recall = len(set(unique[:5]) & relevant_ids) / len(relevant_ids)
    rr = next((1 / (i + 1) for i, doc in enumerate(unique[:10]) if doc in relevant_ids), 0.0)
    dcg = sum(1 / math.log2(i + 2) for i, doc in enumerate(unique[:10]) if doc in relevant_ids)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(10, len(relevant_ids))))
    return {"recall@5": recall, "mrr@10": rr, "ndcg@10": dcg / ideal}
