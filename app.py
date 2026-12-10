from flask import Flask, request, render_template
from whoosh import index, scoring
from whoosh.qparser import MultifieldParser, FuzzyTermPlugin
from whoosh.index import open_dir
import html

app = Flask(__name__)
ix = open_dir("indexdir")


@app.route("/")
def start():
    return render_template("start.html")


@app.route("/search")
def search():
    """
    Main search function. Results sortable by title alphabetically, latest or oldest based on last-modified, and different scoring methods.
    Pagination schema: 10 results per page.
    Fuzzy search possible by including "~" in the search term.
    Corrected search query is suggested if crawler indexed a similar term that does not match exactly.
    """
    q = request.args.get("q", "")
    sort_by = request.args.get("sort") or "bm25"
    page = request.args.get("page", 1, type=int)
    per_page = 10
    if not q:
        return render_template("start.html")

    scoring_models = {
        "bm25": scoring.BM25F(),
        "tfidf": scoring.TF_IDF(),
        "freq": scoring.Frequency(),
    }

    weighting = scoring_models.get(sort_by, scoring.BM25F())
    hits = []
    total_hits = 0
    total_pages = 1
    suggestion = None

    with ix.searcher(weighting=weighting) as searcher:
        parser = MultifieldParser(["title", "content"], schema=ix.schema)
        # added fuzzy search for non-exact word matches
        parser.add_plugin(FuzzyTermPlugin())
        query = parser.parse(q)
        # suggestion for corrected search queries
        corrected = searcher.correct_query(query, q)
        suggestion = corrected.string if corrected.query != query else None

        if sort_by == "title":
            results_page = searcher.search_page(
                query, page, pagelen=per_page, sortedby="title"
            )
        elif sort_by == "oldest":
            results_page = searcher.search_page(
                query, page, pagelen=per_page, sortedby="last_modified"
            )
        elif sort_by == "latest":
            results_page = searcher.search_page(
                query, page, pagelen=per_page, sortedby="last_modified", reverse=True
            )

        else:
            results_page = searcher.search_page(query, page, pagelen=per_page)

        total_hits = results_page.total
        total_pages = results_page.pagecount
        for r in results_page:
            raw_highlight = r.highlights("content", text=r.get("content", ""))
            if not raw_highlight:
                # escape plain text so characters like '<' or '>' don't act as HTML tags
                raw_highlight = html.escape(r.get("content", "")[:200])
            hits.append(
                {
                    "title": r.get("title", r.get("url", "Untitled")),
                    "url": r.get("url"),
                    "highlight": r.highlights("content", text=r.get("content", ""))
                    or r.get("content", "")[:200],
                    "last_modified": r.get("last_modified"),
                }
            )

    return render_template(
        "results.html",
        q=q,
        suggestion=suggestion,
        hits=hits,
        page=page,
        total_hits=total_hits,
        total_pages=total_pages,
        sort=sort_by,
    )


if __name__ == "__main__":
    app.run(debug=True)
