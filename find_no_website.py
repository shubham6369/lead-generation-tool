import os
import pandas as pd
from scraper import scrape_google_maps

def main():
    print("--- Lead Gen: Businesses without Websites ---")
    query = "Hospitals in Lucknow"
    max_leads = 10
    
    print(f"Searching for up to {max_leads} leads for: {query}")
    
    # scrape_google_maps automatically extracts 'Website'
    # It returns 'N/A' if not found.
    leads = scrape_google_maps(query, max_leads)
    
    if not leads:
        print("No leads found.")
        return
        
    df = pd.DataFrame(leads)
    
    # Filter for no website
    # Standard labels in my scraper: 'Name', 'Phone', 'Address', 'Website'
    no_website = df[
        df['Website'].isna() | 
        (df['Website'].astype(str).str.strip().str.upper() == "N/A") |
        (df['Website'].astype(str).str.strip() == "")
    ]
    
    print(f"Total found: {len(df)}")
    print(f"Without website: {len(no_website)}")
    
    if not no_website.empty:
        output = "no_website_leads.xlsx"
        no_website.to_excel(output, index=False, engine='openpyxl')
        print(f"Success! Saved {len(no_website)} leads to {output}")
        print("\nPreview:")
        print(no_website[['Name', 'Phone']].head())
    else:
        print("All found leads have websites listed.")

if __name__ == "__main__":
    main()
