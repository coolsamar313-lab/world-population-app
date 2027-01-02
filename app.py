from flask import Flask, request, render_template_string
import urllib.request
import json

app = Flask(__name__)

def get_world_bank_data(country_code, indicator):
    url = f"https://api.worldbank.org/v2/country/{country_code}/indicator/{indicator}?format=json&per_page=5"
    try:
        req = urllib.request.urlopen(url)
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
        .card { background: #1e293b; padding: 20px; border-radius: 12px; margin-top: 20px; }
        h1 { color: #38bdf8; }
    </style>
</head>
<body>
    <h1>🌍 Global Population Tracker</h1>
    <form method="GET">
        <input type="text" name="codes" placeholder="Enter codes (e.g., WLD, IND, USA)" value="{{ codes }}">
        <button type="submit">Track</button>
    </form>
    {% for item in results %}
    <div class="card">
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
    results = []
    for code in codes:
        name, pop_year, pop = get_world_bank_data(code, "SP.POP.TOTL")
        _, death_year, rate = get_world_bank_data(code, "SP.DYN.CDRT.IN")
        if pop and rate:
            annual = int((pop / 1000) * rate)
            results.append({
                "code": code,
                "name": name,
                "pop_year": pop_year,
                "population": f"{int(pop):,}",
                "death_year": death_year,
                "annual_deaths": f"{annual:,}",
                "daily_deaths": f"{int(annual / 365):,}"
            })
    return render_template_string(HTML_PAGE, codes=codes_input, results=results)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
