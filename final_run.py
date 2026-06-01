import os
import sys
import time
import pandas as pd
from scraper import scrape_google_maps

def log(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    with open("run_log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")

def main():
    if os.path.exists("run_log.txt"):
        os.remove("run_log.txt")
        
    log("=== Lead Generation Runner ===")
    
    query = "Software companies in Lucknow"
    max_leads = 5
    
    log(f"Starting scrape for: {query} (max {max_leads})")
    
    try:
        leads = scrape_google_maps(query, max_leads)
        
        if not leads:
            log("No leads were found.")
            return
            
        df = pd.DataFrame(leads)
        output_file = "leads_latest.csv"
        df.to_csv(output_file, index=False)
        log(f"Success! Saved {len(leads)} leads to {output_file}")
        
        print("\nResults Preview:")
        print(df.head())
        
    except Exception as e:
        log(f"CRITICAL ERROR: {e}")
        import traceback
        log(traceback.format_exc())

if __name__ == "__main__":
    main()
