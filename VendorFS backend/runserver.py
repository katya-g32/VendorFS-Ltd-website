"""
This script runs the VendorFS_backend application using a development server.
"""

from os import environ
from VendorFS_backend import app

from flask import Flask, render_template, request, jsonify
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

# add more websites to search
SEARCH_SITES = {
    "Wikipedia": "https://en.wikipedia.org/wiki/Special:Search?search={query}",
    "Britannica": "https://www.britannica.com/search?query={query}"

}

def scrape_articles(site_url, query):
    """Fetch and parse article links from the site"""
    url = site_url.format(query=query)
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    if response.status_code != 200:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    links = []

    if "wikipedia" in url:
        for a in soup.select(".mw-search-result-heading a"):
            links.append(("https://en.wikipedia.org" + a["href"], a.text))

    elif "britannica" in url:
        for a in soup.select("a.md-crosslink"):  # Britannica link structure
            links.append(("https://www.britannica.com" + a["href"], a.text))

    return links


@app.route("/")
def home():
    return render_template("News.html")


@app.route("/search", methods=["POST"])
def search():
    query = request.form.get("query")
    results = []

    for site, site_url in SEARCH_SITES.items():
        site_results = scrape_articles(site_url, query)
        for link, title in site_results:
            results.append({"site": site, "title": title, "url": link})

    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True)



# if __name__ == '__main__':
#     HOST = environ.get('SERVER_HOST', 'localhost')
#     try:
#         PORT = int(environ.get('SERVER_PORT', '5555'))
#     except ValueError:
#         PORT = 5555
#     app.run(HOST, PORT)
