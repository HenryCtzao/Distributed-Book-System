"""Build a small local reference index. Keep the distributed job for large corpora."""
import argparse
from collections import Counter
from math import log10
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from minisearch.search_call import words


def build(source, output):
    files = sorted(source.rglob("*.txt"))
    if not files:
        raise ValueError("No .txt files found")
    counts = {p.relative_to(source).as_posix(): Counter(words(p.read_text(encoding="utf-8-sig")))
              for p in files}
    df = Counter(term for counts_in_doc in counts.values() for term in counts_in_doc)
    if not df:
        raise ValueError("Corpus contains no words")
    rows = [(doc, term, (1+log10(n))*log10(len(files)/df[term]))
            for doc, freq in counts.items() for term, n in freq.items()]
    table = pa.table(dict(zip(("document", "term", "weight"), map(list, zip(*rows)))))
    with output.open("xb") as stream:
        pq.write_table(table, stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.source, args.output)
