from flask import Flask, request, render_template_string
import urllib.request
import json
import time

app = Flask(__name__)

# In-memory cache: stores (timestamp, name, pop_year, pop, death_year, rate)
CACHE = {}
CACHE_TTL = 3600  # Cache results for 1 hour (3600 seconds)

def get_world_bank_data(country_code, indicator):
    url = f"https://api.worldbank.org/v2/country/{country_code}/indicator/{indicator}?format=json&per_page=5"
    try:
        req = urllib.request.urlopen(url, timeout=5)
        data = json.loads(req.read().decode('utf-8'))
        if len(data) < 2 or not data[1]:
            return None, None, None
        country_name = data[1][0]['country']['value']
        for entry in data[1]:
            if entry['value'] is not None:
                return country_name, entry['date'], entry['value']
    except Exception:
        pass
    return None, None, None

def get_country_stats(code):
    now = time.time()
    if code in CACHE and (now - CACHE[code]["timestamp"] < CACHE_TTL):
        cached = CACHE[code]["data"].copy()
        cached["source"] = "⚡ Instant Cache"
        return cached

    name, pop_year, pop = get_world_bank_data(code, "SP.POP.TOTL")
    _, death_year, rate = get_world_bank_data(code, "SP.DYN.CDRT.IN")
    if pop and rate:
        annual = int((pop / 1000) * rate)
        result = {
            "code": code,
            "name": name,
            "pop_year": pop_year,
            "population": f"{int(pop):,}",
            "death_year": death_year,
            "annual_deaths": f"{annual:,}",
            "daily_deaths": f"{int(annual / 365):,}",
            "source": "🌐 Live World Bank API"
        }
        CACHE[code] = {"timestamp": now, "data": result}
        return result
    return None

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Global Population & Mortality Tracker</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; max-width: 600px; margin: 40px auto; padding: 20px; }
        input, button { padding: 12px; font-size: 16px; border-radius: 8px; border: none; }
        input { width: 65%; background: #1e293b; color: white; }
        button { background: #3b82f6; color: white; font-weight: bold; cursor: pointer; }
        .card { background: #1e293b; padding: 20px; border-radius: 12px; margin-top: 20px; border-left: 4px solid #38bdf8; }
        .error { background: #450a0a; border-left: 4px solid #ef4444; padding: 14px; border-radius: 8px; margin-top: 16px; }
        .badge { font-size: 12px; color: #94a3b8; float: right; }
        h1 { color: #38bdf8; }
    </style>
</head>
<body>
    <h1>🌍 Global Population Tracker</h1>
    <form method="GET">
        <input type="text" name="codes" placeholder="Enter codes (e.g., WLD, IND, USA)" value="{{ codes }}">
        <button type="submit">Track</button>
    </form>
    {% for err in errors %}
    <div class="error">⚠️ Could not find data for country code: <strong>{{ err }}</strong></div>
    {% endfor %}
    {% for item in results %}
    <div class="card">
        <span class="badge">{{ item.source }}</span>
        <h2>{{ item.name }} ({{ item.code }})</h2>
        <p><strong>Population ({{ item.pop_year }}):</strong> {{ item.population }}</p>
        <p><strong>Annual Deaths ({{ item.death_year }} rate):</strong> ~{{ item.annual_deaths }}</p>
        <p><strong>Deaths Per Day:</strong> ~{{ item.daily_deaths }}</p>
    </div>
    {% endfor %}
</body>
</html>
"""

@app.route("/")
def home():
    codes_input = request.args.get("codes", "WLD, IND, USA").upper()
    codes = [c.strip() for c in codes_input.split(",") if c.strip()]
    results, errors = [], []
    for code in codes:
        stats = get_country_stats(code)
        if stats:
            results.append(stats)
        else:
            errors.append(code)
    return render_template_string(HTML_PAGE, codes=codes_input, results=results, errors=errors)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
