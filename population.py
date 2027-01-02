import urllib.request
import json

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

print("=== LIVE WORLD POPULATION & MORTALITY TRACKER (v2.1) ===")
print("Tip: Type one code (IND), multiple codes (IND, USA, CHN), or 'quit' to stop.\n")

while True:
    user_input = input("Enter country code(s): ").strip().upper()
    
    if user_input in ("QUIT", "EXIT", "Q"):
        print("Goodbye!")
        break
        
    if not user_input:
        user_input = "WLD"
        
    codes = [c.strip() for c in user_input.split(",") if c.strip()]
    
    for code in codes:
        name, pop_year, total_population = get_world_bank_data(code, "SP.POP.TOTL")
        _, death_year, death_rate_per_1000 = get_world_bank_data(code, "SP.DYN.CDRT.IN")
        
        if total_population and death_rate_per_1000:
            estimated_annual_deaths = int((total_population / 1000) * death_rate_per_1000)
            deaths_per_day = int(estimated_annual_deaths / 365)
            
            print(f"\n--- {name.upper()} ({code}) ---")
            print(f"Population ({pop_year}): {int(total_population):,}")
            print(f"Annual Deaths ({death_year} rate): ~{estimated_annual_deaths:,}")
            print(f"Deaths Per Day: ~{deaths_per_day:,}")
        else:
            print(f"\n--- {code}: Invalid code or data unavailable ---")
    print()
