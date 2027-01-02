from flask import Flask, request, render_template_string
import urllib.request
import urllib.parse
import json

app = Flask(__name__)

def search_web(query):
    if not query.strip():
        return []
    encoded_query = urllib.parse.quote(query)
    # Queries Wikipedia's live search index (millions of articles)
    url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={encoded_query}&format=json&srlimit=10"
    req = urllib.request.Request(url, headers={"User-Agent": "AustinSearch/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
            results = []
            for item in data.get("query", {}).get("search", []):
                title = item["title"]
                # Clean HTML highlight tags from snippet
                snippet = item["snippet"].replace('<span class="searchmatch">', '').replace('</span>', '')
                page_url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
                results.append({
                    "title": title,
                    "url": page_url,
                    "snippet": snippet + "...",
                    "wordcount": item.get("wordcount", 0)
                })
            return results
    except Exception:
        return []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ query + ' - ' if query else '' }}AustinSearch</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 0; background: #fff; color: #202124; }
        .home-container { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 80vh; padding: 20px; }
        .logo { font-size: 56px; font-weight: bold; letter-spacing: -2px; margin-bottom: 24px; }
        .logo span:nth-child(1) { color: #4285F4; }
        .logo span:nth-child(2) { color: #EA4335; }
        .logo span:nth-child(3) { color: #FBBC05; }
        .logo span:nth-child(4) { color: #4285F4; }
        .logo span:nth-child(5) { color: #34A853; }
        .logo span:nth-child(6) { color: #EA4335; }
        .search-box { width: 100%; max-width: 560px; display: flex; border: 1px solid #dfe1e5; border-radius: 24px; padding: 10px 18px; box-shadow: 0 1px 6px rgba(32,33,36,0.12); }
        .search-box input { flex: 1; border: none; outline: none; font-size: 16px; }
        .btn { margin-top: 20px; padding: 10px 20px; background: #f8f9fa; border: 1px solid #f8f9fa; border-radius: 4px; font-size: 14px; cursor: pointer; color: #3c4043; }
        .btn:hover { border-color: #dadce0; }
        .header { display: flex; align-items: center; padding: 16px 24px; border-bottom: 1px solid #ebebeb; gap: 20px; flex-wrap: wrap; }
        .header .logo { font-size: 26px; margin: 0; text-decoration: none; }
        .results { max-width: 650px; padding: 20px 24px; }
        .result-item { margin-bottom: 26px; }
        .result-url { font-size: 13px; color: #202124; margin-bottom: 4px; }
        .result-title { font-size: 20px; color: #1a0dab; text-decoration: none; display: block; margin-bottom: 4px; }
        .result-title:hover { text-decoration: underline; }
        .result-snippet { font-size: 14px; color: #4d5156; line-height: 1.5; }
    </style>
</head>
<body>
    {% if not query %}
    <div class="home-container">
        <div class="logo"><span>A</span><span>u</span><span>s</span><span>t</span><span>i</span><span>n</span></div>
        <form class="search-box" method="GET">
            <input type="text" name="q" placeholder="Search the world's knowledge..." autofocus>
        </form>
        <form method="GET">
            <button class="btn" type="submit" onclick="this.form.q.value=document.querySelector('input[name=q]').value">Austin Search</button>
            <input type="hidden" name="q">
        </form>
    </div>
    {% else %}
    <div class="header">
        <a href="/" class="logo"><span>A</span><span>u</span><span>s</span><span>t</span><span>i</span><span>n</span></a>
        <form class="search-box" method="GET">
            <input type="text" name="q" value="{{ query }}">
        </form>
    </div>
    <div class="results">
        <p style="color:#70757a; font-size:13px;">Found {{ results|length }} top ranked results for <strong>{{ query }}</strong></p>
        {% for item in results %}
        <div class="result-item">
            <div class="result-url">{{ item.url }}</div>
            <a class="result-title" href="{{ item.url }}" target="_blank">{{ item.title }}</a>
            <div class="result-snippet">{{ item.snippet }} ({{ item.wordcount }} words)</div>
        </div>
        {% endfor %}
    </div>
    {% endif %}
</body>
</html>
"""

@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    results = search_web(query) if query else []
    return render_template_string(HTML_TEMPLATE, query=query, results=results)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
