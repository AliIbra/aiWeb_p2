# Web Search Engine

 A web search engine that crawls web pages, builds a full-text search index locally, and provides a search interface with highlighted keyword.

HOW TO RUN

1.Create a virtual environment and install requirements.txt

2.Run crawler.py to generate indexdir folder

3.Run app.py 

4.Open your browser and go to http://127.0.0.1:5000 and start searching.

# Features

Fuzzy search: Including the "~" character with your search term allows results with close matches but not exact matches to display.

Corrected search suggestion: "Did you mean to search for SUGGESTION" for other closely matched terms indexed by the crawler to check for typos.

Sorting Options: Results can be sorted based on alphabetical order of title, latest or oldest results first, and other scoring methods.

Pagination: Whoosh serves 10 results by default, but our modifications allow more than 10 results, split into multiple pages.
