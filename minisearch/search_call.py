"""Read the search postings stored in Parquet."""
import heapq
import os
from pathlib import Path
import re

import pyarrow.dataset as ds

DEFAULT_INDEX = Path(__file__).resolve().parent.parent / "tfidf-index"


def words(text):
    return re.findall(r"\w+", text.lower())


def search(query, topN, *, index_path=None):
    """Return the number of displayed hits and their (score, document) pairs."""
    tokens = set(words(query))
    if not tokens or topN <= 0:
        return 0, []

    path = Path(index_path or os.environ.get("MINISEARCH_INDEX_PATH", DEFAULT_INDEX))
    index = ds.dataset(str(path), format="parquet")
    columns = ("document", "term", "weight")
    if not set(columns).issubset(index.schema.names):
        # In the original Spark output _1 is the term and _2 the book.
        columns = ("_2", "_1", "_3")
    document_col, term_col, weight_col = columns
    batches = index.to_batches(columns=list(columns), filter=ds.field(term_col).isin(sorted(tokens)))

    scores = {}
    for batch in batches:
        postings = [batch[name].to_pylist() for name in columns]
        for document, _, weight in zip(*postings):
            score, matched = scores.get(document, (0.0, 0))
            scores[document] = (score + weight, matched + 1)

    hits = heapq.nlargest(
        topN,
        ((score * matched / len(tokens), document) for document, (score, matched) in scores.items()),
    )
    return len(hits), hits
