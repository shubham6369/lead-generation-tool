from scraper import scrape_google_maps
import pandas as pd
import os

def main():
    query = "Software companies in Lucknow"
    max_leads = 5
    
    print(f"Scraping leads for '{query}'...")
    leads = scrape_google_maps(query, max_leads)
    
    if not leads:
        print("No leads found.")
        return
        
    df = pd.DataFrame(leads)
    df.to_csv("leads_lucknow.csv", index=False)
    print(f"Saved {len(leads)} leads to leads_lucknow.csv")

if __name__ == "__main__":
    main()
