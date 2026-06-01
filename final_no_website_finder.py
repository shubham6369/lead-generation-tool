import os
import pandas as pd # type: ignore
from scraper import scrape_google_maps # type: ignore

def get_no_website_leads(query="Software companies in Lucknow", max_results=10):
    print(f"--- Goal: Find businesses with NO website ---")
    
    # 1. Scrape data
    print(f"Searching for: {query}")
    leads = scrape_google_maps(query, max_results)
    
    if not leads:
        print("No leads found.")
        return
        
    df = pd.DataFrame(leads)
    
    # Standardize column name check (case-insensitive)
    df.columns = [c.lower() for c in df.columns]
    
    if 'website' not in df.columns:
        print("Error: Website data missing from scraper results.")
        return
        
    # 2. Filter for NO website
    # Missing websites appear as 'N/A' or NaN
    no_website_mask = (
        df['website'].isna() | 
        (df['website'].astype(str).str.strip().str.upper() == "N/A") |
        (df['website'].astype(str).str.strip() == "")
    )
    
    no_website_df = df[no_website_mask].copy()
    
    print(f"Total checked: {len(df)}")
    print(f"Without website: {len(no_website_df)}")
    
    # 3. Save to Excel
    if not no_website_df.empty:
        # Re-title columns for professional look
        output_file = f"no_website_leads_{query.replace(' ', '_')}.xlsx"
        
        # Cleanup column names for display
        display_df = no_website_df.rename(columns={
            "name": "Business Name",
            "phone": "Phone Number",
            "address": "Address",
            "website": "Website"
        })
        
        # Keep only main columns
        cols_to_keep = ["Business Name", "Phone Number", "Address", "Website"]
        existing_cols = [c for c in cols_to_keep if c in display_df.columns]
        
        display_df[existing_cols].to_excel(output_file, index=False, engine='openpyxl')
        print(f"Success! Saved {len(no_website_df)} leads to {output_file}")
        
        # Show a quick table in the terminal
        print("\n--- Preview of Leads with No Website ---")
        print(display_df[existing_cols].head())
    else:
        print("No businesses without websites were found in this search.")

if __name__ == "__main__":
    import sys
    query_str = sys.argv[1] if len(sys.argv) > 1 else "Dentists in Lucknow"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    get_no_website_leads(query_str, limit)
