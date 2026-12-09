from email.utils import parsedate_to_datetime
import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin
from whoosh.index import create_in
from whoosh.fields import *

root = "http://info.cern.ch/hypertext/WWW/TheProject.html"
allowed_prefix = "http://info.cern.ch/hypertext/WWW/"

# search index structure 
schema = Schema(
    url=ID(stored=True),
    title=TEXT(stored=True, sortable= True),
    content=TEXT(stored=True),
    last_modified=DATETIME(stored=True, sortable=True),
)
# creating the index dir 
os.makedirs("indexdir", exist_ok=True)
ix = create_in("indexdir", schema)
writer = ix.writer()

# utl queue
agenda = [root]
visited = set()

while agenda:
    url = agenda.pop()
    if url in visited:
        continue
    visited.add(url)

    try: 
         r = requests.get(
             url,
             headers={"User-Agent": "AIWebPageCheck/1.0"},
             timeout=15,
             verify = False,
        )
    except requests.exceptions.RequestException as e:
        print (f"unable to fetch the url {url}: {e}")
        continue

    print("Get", r.status_code, r.url)
    if r.status_code != 200:
        continue

    soup = BeautifulSoup(r.content, "html.parser")

    title = soup.title.string.strip() if soup.title and soup.title.string else url
    text = soup.get_text(" ", strip=True)
    # parse HTML header for last_modified date information.
    raw_date = r.headers.get("Last-Modified")
    last_modified = (
        parsedate_to_datetime(raw_date).replace(tzinfo=None) if raw_date else None
    )

    # write fields to index file
    writer.add_document(
        url=r.url, title=title, content=text, last_modified=last_modified
    )

    for link in soup.select("a[href]"):
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        # force the crawler to stay inside the allowed prefix
        if target.startswith(allowed_prefix):
            print("Found ", target)
            # filter for duplication
            if target not in visited and target not in agenda:
                agenda.append(target)
                
    # pause crawling after each page
    time.sleep(0.3)

writer.commit()
