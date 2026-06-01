import os
import sys
import pandas as pd

# Add the omkar-scraper directory to sys.path so we can import from it
sys.path.append(os.path.abspath("omkar-scraper"))

from src.scraper import scrape_places

def run_omkar_scraper(query, max_results=2):
    print(f"Running OmkarCloud Scraper for: {query}")
    
    # Structure based on src/gmaps.py and src/scraper.py
    data = {
        "query": query,
        "max": max_results,
        "lang": "en",
        "geo_coordinates": "",
        "zoom": 13,
    }
    
    try:
        # returns {"query": query, "places": places}
        results = scrape_places(data)
        places = results.get("places", [])
        
        print(f"Found {len(places)} results.")
        return places
    except Exception as e:
        print(f"Error during scraping: {e}")
        return []

if __name__ == "__main__":
    query = "Hospitals in Lucknow"
    max_leads = 2
    
    leads = run_omkar_scraper(query, max_leads)
    
    if leads:
        df = pd.DataFrame(leads)
        df.to_csv("test_leads.csv", index=False)
        print("Leads saved to test_leads.csv")
    else:
        print("No leads found.")
