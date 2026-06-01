import time
import os
import pandas as pd # type: ignore
from playwright.sync_api import sync_playwright, Page # type: ignore

def extract_details(page: Page):
    try:
        page.wait_for_selector("h1.DUwDvf", timeout=5000)
        
        name_el = page.query_selector("h1.DUwDvf")
        name = name_el.inner_text().strip() if name_el else "N/A"
        
        phone_element = page.query_selector("button[data-item-id^='phone:tel:']")
        phone = phone_element.get_attribute("data-item-id").split(":")[-1] if phone_element else "N/A"
        
        address_element = page.query_selector("button[data-item-id='address']")
        address = address_element.inner_text().strip() if address_element else "N/A"
            
        website_element = page.query_selector("a[data-item-id='authority']") or page.query_selector("a[aria-label^='Website']")
        website = website_element.get_attribute("href") if website_element else "N/A"

        rating = "N/A"
        rating_el = page.query_selector("span.ce4yZ") or page.query_selector("div.F7nice span")
        if rating_el:
            rating_text = rating_el.inner_text().strip()
            if rating_text and rating_text[0].isdigit():
                rating = rating_text.split(" ")[0]

        return {
            "name": name,
            "phone": phone,
            "address": address,
            "website": website,
            "rating": rating
        }
    except Exception as e:
        return None

def generate_leads():
    print("==================================================")
    print("      NO-WEBSITE LEAD GENERATION TOOL")
    print("==================================================\n")
    
    # 1. Get user input
    business_type = input("Enter Business Type (e.g., Gyms, Dentists, Plumbers): ").strip()
    location = input("Enter Location (e.g., Lucknow, Mumbai, New York): ").strip()
    
    try:
        target_leads = int(input("How many leads to find? (e.g., 20): ").strip())
    except ValueError:
        target_leads = 10
        print("Invalid number. Defaulting to 10.")
        
    query = f"{business_type} in {location}"
    print(f"\n[Search] Searching Google Maps for: '{query}'")
    print(f"[Target] Find {target_leads} businesses WITHOUT websites...")

    results = []
    seen_names = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page: Page = context.new_page()
        
        import urllib.parse
        search_url = f"https://www.google.com/maps/search/{urllib.parse.quote(query)}"
        
        try:
            page.goto(search_url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
        except Exception as e:
            print(f"[Error] Failed to load Maps: {e}")
            browser.close()
            return
            
        # Dismiss cookies if they appear
        try:
            for selector in ["button:has-text('Accept all')", "button:has-text('I agree')"]:
                if page.query_selector(selector):
                    page.click(selector)
                    page.wait_for_load_state("load")
                    break
        except Exception: pass
            
        print("[Status] Waiting for results to load...")
        try:
            page.wait_for_selector("div[role='feed'], h1.DUwDvf", timeout=30000)
        except Exception:
            print("[Warning] Initial results timed out. Proceeding anyway.")

        start_time = time.time()
        
        # Scraping Loop
        while len(results) < target_leads:
            # Scroll to load more items
            feed = page.query_selector("div[role='feed']") # type: ignore
            if feed:
                feed.evaluate("el => el.scrollBy(0, 1500)")
                time.sleep(2)
                
            # Find all visible listings
            items = page.query_selector_all("a.hfpxzc") # type: ignore
            
            if not items:
                time.sleep(2)
                continue

            for item in items:
                if len(results) >= target_leads:
                    break
                    
                name = item.get_attribute("aria-label")
                if not name or name in seen_names: 
                    continue
                    
                try:
                    # Click listing to open details panel
                    item.click()
                    time.sleep(2.5) # Wait for animation to finish
                    
                    details = extract_details(page)
                    if not details: continue
                        
                    seen_names.add(details['name'])
                    
                    # Logic: Only save if they have NO website (common request for this CLI tool)
                    is_no_website = details['website'] == "N/A" or not str(details['website']).strip()
                    
                    if is_no_website:
                        # Add WhatsApp Link for convenience
                        wa_link = "N/A"
                        if details['phone'] != "N/A":
                            clean_phone = "".join(filter(str.isdigit, details['phone']))
                            wa_link = f"https://wa.me/{clean_phone}"
                        
                        details['whatsapp'] = wa_link
                        results.append(details)
                        
                        print(f"[Done] Found [{len(results)}/{target_leads}]: {details['name']}")
                        print(f"   Phone: {details['phone']} | Rating: {details['rating']}")
                        if wa_link != "N/A":
                            print(f"   WhatsApp: {wa_link}")
                    else:
                        print(f"[Skip] Skipped (Has Website): {details['name']}")
                        
                except Exception as e:
                    continue
            
            if "reached the end of the list" in str(page.content()).lower(): # type: ignore
                print("\n[Stop] Reached the end of Google Maps results.")
                break

        browser.close()

    # 3. Export to Excel
    print("\n==================================================")
    if not results:
        print("[Empty] No businesses found without a website.")
    else:
        df = pd.DataFrame(results)
        filename = f"No_Website_{business_type.replace(' ', '')}_{location.replace(' ', '')}.xlsx"
        
        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"[Success] Total Leads Found: {len(results)}")
        print(f"[File] Saved to: {os.path.abspath(filename)}")
    print("==================================================")

if __name__ == "__main__":
    generate_leads()
