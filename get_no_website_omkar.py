import os
import sys
import pandas as pd

# Add omkar-scraper to path
sys.path.append(os.path.abspath("omkar-scraper"))
from src.scraper import scrape_places

def find_leads_with_no_website(query, max_results=10):
    print(f"Searching for: {query}")
    
    # Structure for omkar-scraper
    data = {
        "query": query,
        "max": max_results,
        "lang": "en",
        "geo_coordinates": "",
        "zoom": 13,
    }
    
    try:
        # Note: scrape_places returns a dict {"query": ..., "places": [...]}
        results = scrape_places(data)
        places = results.get("places", [])
        
        if not places:
            print("No leads found.")
            return
            
        df = pd.DataFrame(places)
        
        # Check for website column
        # In Omkar scraper, the column is usually 'website'
        if 'website' not in df.columns:
            print("⚠️ No 'website' column found in results.")
            # If there's no website column at all, maybe all are considered "no website"?
            # Let's check other columns
            print("Available columns:", df.columns.tolist())
            return

        # Filter: Website is None, empty string, or "N/A"
        no_website_df = df[
            df['website'].isna() | 
            (df['website'].astype(str).str.strip() == "") |
            (df['website'].astype(str).str.strip().str.upper() == "N/A")
        ].copy()
        
        print(f"Total leads checked: {len(df)}")
        print(f"Leads without website: {len(no_website_df)}")
        
        if not no_website_df.empty:
            output_file = "no_website_leads.xlsx"
            no_website_df.to_excel(output_file, index=False, engine='openpyxl')
            print(f"Saved to {output_file}")
            print("\nPreview of leads:")
            # Display name and phone if they exist
            cols = [c for c in ["name", "phone", "address"] if c in no_website_df.columns]
            print(no_website_df[cols].head())
        else:
            print("All found leads have websites.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "Software Companies in Lucknow"
    m = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    find_leads_with_no_website(q, m)
