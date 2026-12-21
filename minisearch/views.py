"""Render the book search form and ranked results."""
from django.shortcuts import render

from .search_call import search


def search_index(request):
    keyword = request.GET.get("keyword", "").strip()
    count, results = search(keyword, topN=20) if keyword else (0, [])
    return render(
        request,
        "index.html",
        {"results": results, "count": count, "search_term": keyword},
    )


index = search_index

