# Book search · reproducibility notes

The original class project shipped a Spark TF-IDF index. The current revision separates offline indexing from interactive queries. A local Python reference builder is for small UTF-8 test corpora only. The existing index is still readable. A Spark service is unnecessary for lookup.

## Reproduce

Use Python 3.13 in a clean virtual environment. From the directory containing manage.py run

    python -m pip install -r requirements.txt
    python -m unittest -v test_retrieval
    python evaluate_search.py
    python manage.py runserver 127.0.0.1:8000

Visit http://127.0.0.1:8000/search?keyword=war%20peace on your machine. The historical Django settings are for local development only. Do not expose this server to the internet.

To index a small corpus put one book per .txt file under data and run

    python index_local.py data books.parquet

Set MINISEARCH_INDEX_PATH to the absolute path of books.parquet before starting Django. Leave it unset to use the original four tfidf-index shards. The regression test for those shards expects the original corpus. It skips when unavailable. Do not commit private books, derived indices or databases.

## What changed and what was checked

In the original 7,432,645-row archive, _1 holds a term and _2 a filename. The old query compared words to _2. The reader now filters terms on disk with PyArrow, supports named columns, reports actual hits and skips punctuation-only queries. It uses the original coverage adjustment. For each document sum matched weights, multiply by its matched term count and divide by the number of unique query terms. Break ties by descending document name. The reference builder uses (1 + log10(tf)) times log10(N/df), where N counts input files.

Five top-10 results were compared locally against an independent full scan of the same postings. The queries were war peace, alice wonderland, science, neverfoundxyzzzzz and art of war. Rankings and scores matched. This checks implementation agreement, not relevance. The source text of the archived index was not rebuilt.

The eight-query synthetic exercise in evaluate_search.py uses one hand-defined relevant file per query. Plain sum and coverage each scored 0.875 on Recall@3 and nDCG@3. Both missed the synonym-only travel query. This fixture cannot establish a ranking advantage. A future experiment needs independent judgments, a held-out query set, paired uncertainty intervals and measured latency on documented hardware.

This revision was prepared with coding-assistant help. Historical coursework and later validation are separate contributions.
