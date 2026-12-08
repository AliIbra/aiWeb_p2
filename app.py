from flask import Flask, request, render_template
from whoosh import index
from whoosh.qparser import MultifieldParser
from whoosh.index import open_dir

app = Flask(__name__)
ix = open_dir("indexdir")

@app.route("/")
def start():
    return render_template('start.html')

@app.route("/search")
def search():
    q = request.args.get("q","")
    if not q:
        return render_template('start.html')

    hits = []
    with ix.searcher() as searcher:
        parser = MultifieldParser(["title","content"],schema=ix.schema)
        query = parser.parse(q)
        results = searcher.search(query)
        for r in results:
           hits.append({
                "title": r.get("title", r.get("url", "Untitled")),
                "url": r.get("url"),
                "highlight": r.highlights("content", text=r.get("content", "")) or r.get("content", "")[:200],
            })
    
    return render_template("results.html", q=q, hits=hits)

if __name__ == "__main__":
    app.run(debug=True)
