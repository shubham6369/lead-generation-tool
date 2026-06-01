import os
import sys
import pandas as pd

# Add the omkar-scraper directory to sys.path so we can import from it
sys.path.append(os.path.abspath("omkar-scraper"))

from src.scraper import scrape_places

def run_omkar_scraper(query, max_results=10):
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
    query = input("Enter search query for Omkar Scraper: ") or "Restaurants in Lucknow"
    max_leads = int(input("How many leads to scrape? (default 10): ") or 10)
    
    leads = run_omkar_scraper(query, max_leads)
    
    if leads:
        df = pd.DataFrame(leads)
        # Select key columns for our use case
        available_cols = df.columns.tolist()
        interest_cols = ["name", "phone", "address", "website"]
        present_cols = [c for c in interest_cols if c in available_cols]
        
        # Save to sheet
        df.to_csv("omkar_leads.csv", index=False)
        df.to_excel("omkar_leads.xlsx", index=False, engine='openpyxl')
        print("Leads saved to omkar_leads.csv and omkar_leads.xlsx")
        
        # Ask for outreach
        do_outreach = input("\nDo you want to start WhatsApp outreach now? (y/n): ")
        if do_outreach.lower() == 'y':
            from whatsapp_bot import send_whatsapp_messages
            # Rename columns to match existing bot expectations if necessary
            # The bot expects 'Name' and 'Phone'
            rename_map = {}
            if 'name' in df.columns: rename_map['name'] = 'Name'
            if 'phone' in df.columns: rename_map['phone'] = 'Phone'
            
            df_for_bot = df.rename(columns=rename_map)
            df_for_bot.to_csv("bot_temp_leads.csv", index=False)
            
            template = "Hello {name},\n\nI saw your business on Google Maps. We help growth. Interested?\n\nRegards,\nAutomation Agent"
            send_whatsapp_messages("bot_temp_leads.csv", template)
    else:
        print("No leads found.")
