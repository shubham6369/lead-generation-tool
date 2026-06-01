import os
import pandas as pd # type: ignore
from scraper import scrape_google_maps # type: ignore

def auto_get_no_website(query="Software companies in Lucknow", max_leads=10):
    print(f"--- Running Auto-Filter for: {query} ---")
    
    leads = scrape_google_maps(query, max_leads)
    
    if not leads:
        print("No leads found.")
        return
        
    df = pd.DataFrame(leads)
    df.columns = [c.lower() for c in df.columns]
    
    # Filter for NO website
    no_website = df[
        df['website'].isna() | 
        (df['website'].astype(str).str.strip().str.upper() == "N/A") |
        (df['website'].astype(str).str.strip() == "")
    ]
    
    if no_website.empty:
        print("All found leads have websites.")
        return
        
    output = "no_website_results.xlsx"
    no_website.to_excel(output, index=False, engine='openpyxl')
    print(f"Success! Saved {len(no_website)} leads without websites to {output}")

if __name__ == "__main__":
    import sys
    q = sys.argv[1] if len(sys.argv) > 1 else "Gyms in Lucknow"
    m = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    auto_get_no_website(q, m)
