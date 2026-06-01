import os
import sys
import pandas as pd # type: ignore

# Add the scraper directory to path so we can import 'src'
sys.path.append(os.path.join(os.getcwd(), "omkar-scraper"))

try:
    from src.scraper import scrape_places # type: ignore
except ImportError:
    print("Error: Could not find omkar-scraper. Please make sure the folder exists.")
    sys.exit(1)

def run_no_website_finder():
    print("=== Finding Businesses with No Website (Omkar Engine) ===")
    
    query = sys.argv[1] if len(sys.argv) > 1 else "Hospitals in Lucknow"
    max_to_check = int(sys.argv[2]) if len(sys.argv) > 2 else 5

    print(f"\n[1/3] Scraping Google Maps for '{query}'...")
    
    # Form the data object for the scraper
    scraper_input = {
        "query": query,
        "max": max_to_check,
        "lang": "en",
        "geo_coordinates": "",
        "zoom": 13,
    }
    
    try:
        # returns {"query": ..., "places": [...]}
        results = scrape_places(scraper_input)
        places = results.get("places", [])
        
        if not places:
            print("No leads found.")
            return

        df = pd.DataFrame(places)
        
        # 2. Filter for No Website
        # Omkar scraper uses 'website' column.
        print(f"[2/3] Filtering {len(df)} leads for missing websites...")
        
        # Filter: website is None, empty, or 'N/A'
        no_website_df = df[
            df['website'].isna() | 
            (df['website'].astype(str).str.strip() == "") |
            (df['website'].astype(str).str.strip().str.upper() == "N/A")
        ].copy()
        
        print(f"Found {len(no_website_df)} businesses without a website.")
        
        if no_website_df.empty:
            print("All found businesses have websites listed.")
            return
            
        # 3. Export to Excel
        output_file = f"no_website_leads_{query.replace(' ', '_')}.xlsx"
        
        # Format for export
        cols = ["name", "phone", "address", "website"]
        final_cols = [c for c in cols if c in no_website_df.columns]
        
        no_website_df[final_cols].to_excel(output_file, index=False, engine='openpyxl')
        
        print(f"\nSUCCESS! File saved to: {os.path.abspath(output_file)}")
        print("\n--- Summary ---")
        print(no_website_df[final_cols].head())
        
    except Exception as e:
        print(f"Error during execution: {e}")

if __name__ == "__main__":
    run_no_website_finder()
