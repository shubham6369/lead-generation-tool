import os
import pandas as pd
from scraper import scrape_google_maps

def get_no_website_leads():
    print("=== Business Without Website Scraper ===")
    
    # 1. Get Query
    query = input("Enter search query (e.g. 'Gyms in Lucknow'): ") or "Software companies in Lucknow"
    max_to_check = int(input("How many businesses to check? (default 10): ") or 10)
    
    print(f"\n[1/3] Scraping Google Maps for '{query}'...")
    leads = scrape_google_maps(query, max_to_check)
    
    if not leads:
        print("❌ No businesses found for this query.")
        return
    
    df = pd.DataFrame(leads)
    
    # 2. Filter for "No Website"
    # The scraper returns "N/A" for missing websites
    print(f"[2/3] Filtering {len(df)} businesses for missing websites...")
    
    # Use lowercase columns for safer check
    df.columns = [c.lower() for c in df.columns]
    
    no_website = df[
        df['website'].isna() | 
        (df['website'].astype(str).str.strip().str.upper() == "N/A") |
        (df['website'].astype(str).str.strip() == "")
    ].copy()
    
    print(f"📊 Found {len(no_website)} businesses with NO website.")
    
    if no_website.empty:
        print("✅ All found businesses already have a website!")
        return
    
    # 3. Save to Excel
    output_file = "leads_no_website.xlsx"
    
    # Rename for professional look
    rename_map = {
        "name": "Business Name",
        "phone": "Phone Number",
        "address": "Address",
        "website": "Website URL"
    }
    no_website = no_website.rename(columns=rename_map)
    
    # Final data selection
    final_df = no_website[["Business Name", "Phone Number", "Address", "Website URL"]]
    
    print(f"[3/3] Saving {len(final_df)} leads to {output_file}...")
    final_df.to_excel(output_file, index=False, engine='openpyxl')
    
    print(f"\n✅ SUCCESS! File saved: {os.path.abspath(output_file)}")
    print("\nPreview:")
    print(final_df.head())

if __name__ == "__main__":
    get_no_website_leads()
