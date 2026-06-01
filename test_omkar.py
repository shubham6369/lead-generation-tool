import os
import sys
import pandas as pd

print("Script started...")
sys.stdout.flush()

# Add the omkar-scraper directory to sys.path
omkar_path = os.path.abspath("omkar-scraper")
print(f"Adding {omkar_path} to sys.path")
sys.path.append(omkar_path)

try:
    print("Importing scrape_places...")
    sys.stdout.flush()
    from src.scraper import scrape_places
    print("Import successful.")
except Exception as e:
    print(f"Import failed: {e}")
    sys.exit(1)

def run_omkar_scraper(query, max_results=2):
    print(f"Running OmkarCloud Scraper for: {query}")
    sys.stdout.flush()
    
    data = {
        "query": query,
        "max": max_results,
        "lang": "en",
        "geo_coordinates": "",
        "zoom": 13,
    }
    
    try:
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
        df.to_csv("test_leads_final.csv", index=False)
        print("Leads saved to test_leads_final.csv")
    else:
        print("No leads found.")
    print("Script finished.")
