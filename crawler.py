import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin
from whoosh.index import create_in
from whoosh.fields import *

root = "https://info.cern.ch/hypertext/WWW/TheProject.html"
allowed_prefix = "https://info.cern.ch/hypertext/WWW/"

schema = Schema(url=ID(stored=True), title=TEXT(stored=True), content=TEXT(stored=True))
# Ensure the directory exists before creating the index
os.makedirs("indexdir", exist_ok=True)
ix = create_in("indexdir", schema)
ix = create_in("indexdir", schema)
writer = ix.writer()

agenda = [root]
visited = set()

while agenda:
    url = agenda.pop()
    if url in visited:
        continue
    visited.add(url)

    r = requests.get(
        url,
        headers={"User-Agent": "AIWebPageCheck/1.0"},
        timeout=15,
        verify = False,
    )

    print("Get", r.status_code, r.url)
    if r.status_code != 200:
        continue

    soup = BeautifulSoup(r.content, "html.parser")

    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = soup.get_text(" ", strip=True)
    writer.add_document(url=r.url, title=title, content=text)

    for link in soup.select("a[href]"):
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        if target.startswith(allowed_prefix):
            print("Found ", target)
            if target not in visited and target not in agenda:
                agenda.append(target)

writer.commit()
