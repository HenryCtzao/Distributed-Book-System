"""Small hand-judged fixture. Single relevant book per query; no training."""
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import json

import pyarrow.parquet as pq

from index_local import build
from minisearch.search_call import search

BOOKS = {
    "garden": "garden soil growing herbs compost",
    "recipes": "garden herbs cooking food recipes",
    "river": "river water basin ecology",
    "boat": "river boat navigation sailing",
    "lake": "lake water ecology wildlife",
    "market": "market market market market market market price",
    "food": "market food local recipes",
    "travel": "local travel navigation city",
}
CASES = {"garden soil": "garden", "cooking herbs": "recipes",
         "river ecology": "river", "boat river": "boat",
         "water wildlife": "lake", "market food": "food",
         "local navigation": "travel", "neighborhood tourism": "travel"}


def evaluate(root):
    for title, text in BOOKS.items():
        (root / (title + ".txt")).write_text(text, encoding="utf8")
    path = root / "test.parquet"
    build(root, path)
    rows = pq.read_table(path).to_pylist()
    ranks = {"sum": [], "coverage": []}
    for query, relevant in CASES.items():
        scores = {}
        for row in rows:
            if row["term"] in query.split():
                doc = row["document"]
                scores[doc] = scores.get(doc, 0) + row["weight"]
        baseline = sorted(scores, key=lambda d: (scores[d], d), reverse=True)
        hits = [d for _, d in search(query, 3, index_path=path)[1]]
        for method, order in [("sum", baseline[:3]), ("coverage", hits)]:
            gold = relevant + ".txt"
            ranks[method].append(order.index(gold)+1 if gold in order else 0)
    for method, values in ranks.items():
        print(json.dumps(dict(method=method, ranks=values,
            recall_at_3=sum(bool(k) for k in values)/len(values),
            ndcg_at_3=round(sum(1/math.log2(k+1) for k in values if k)/len(values), 5))))


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        evaluate(Path(tmp))

