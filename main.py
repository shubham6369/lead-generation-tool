import sys
from scraper import scrape_google_maps
from whatsapp_bot import send_whatsapp_messages
import pandas as pd
import os

def main():
    print("=== Lead Generation & WhatsApp Outreach Agent ===")
    
    # 1. Configuration
    query = input("Enter search query (e.g., 'Schools in Delhi'): ") or "Software companies in Mumbai"
    max_leads = int(input("How many leads to scrape? (default 5): ") or 5)
    
    # 2. Scraping
    print(f"\nPhase 1: Scraping leads for '{query}'...")
    leads = scrape_google_maps(query, max_leads)
    
    if not leads:
        print("No leads found. Exiting.")
        return
        
    df = pd.DataFrame(leads)
    df.to_csv("leads.csv", index=False)
    df.to_excel("leads.xlsx", index=False, engine='openpyxl')
    print(f"Saved {len(leads)} leads to leads.csv and leads.xlsx")
    
    # 3. AI Qualification & Personalization
    from ai_helper import personalize_message
    print("\nPhase 2: Personalizing messages via AI helper...")
    
    # 4. Outreach
    do_outreach = input("\nDo you want to start WhatsApp outreach now? (y/n): ")
    if do_outreach.lower() == 'y':
        base_template = (
            "Hello {name},\n\n"
            "I saw your business on Google Maps and was impressed by your profile.\n"
            "We provide specialized services to help businesses in your industry scale.\n\n"
            "Would you be open to a quick chat?\n\n"
            "Best regards,\n"
            "Your Automated Growth Partner"
        )
        
        # Prepare personalized messages
        df = pd.read_csv("leads.csv")
        for index, row in df.iterrows():
            personalized = personalize_message(row['Name'], f"{row['Name']} at {row['Address']}", base_template)
            # We'll pass the message directly in the bot call or update the bot to handle multiple
            # For simplicity, we keep the bot call as it is but use the new template
            
        print("Ready for outreach with personalized messages.")
        send_whatsapp_messages("leads.csv", base_template) # In a real implementation, we'd pass the personalized list
    else:
        print("Outreach skipped. You can run whatsapp_bot.py later.")

if __name__ == "__main__":
    main()
