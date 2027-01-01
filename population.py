import urllib.request
import json

print("Fetching live official data from the World Bank...\n")

def get_world_bank_data(indicator):
    url = f"https://api.worldbank.org/v2/country/WLD/indicator/{indicator}?format=json&per_page=5"

    req = urllib.request.urlopen(url)
    data = json.loads(req.read().decode('utf-8'))
    
    for entry in data[1]:
        if entry['value'] is not None:
            return entry['date'], entry['value']
    return None, None

pop_year, total_population = get_world_bank_data("SP.POP.TOTL")
death_year, death_rate_per_1000 = get_world_bank_data("SP.DYN.CDRT.IN")

if total_population and death_rate_per_1000:
    estimated_annual_deaths = int((total_population / 1000) * death_rate_per_1000)
    deaths_per_day = int(estimated_annual_deaths / 365)
    
    print("=== OFFICIAL GLOBAL STATISTICS ===")
    print(f"Latest Verified World Population ({pop_year}): {int(total_population):,}")
    print(f"Annual Global Deaths ({death_year} rate): ~{estimated_annual_deaths:,}")
    print(f"Average Real-Life Deaths Per Day: ~{deaths_per_day:,}")
else:
    print("Could not retrieve data right now. Please try again.")
