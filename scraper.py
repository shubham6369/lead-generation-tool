import time
import pandas as pd # type: ignore
from playwright.sync_api import sync_playwright, Page # type: ignore

def extract_details(page: Page):
    try:
        # Wait for the heading in the side panel
        page.wait_for_selector("h1.DUwDvf", timeout=5000)
        name = "N/A"
        name_el = page.query_selector("h1.DUwDvf")
        if name_el:
            name = name_el.inner_text().strip()
        
        phone = "N/A"
        phone_element = page.query_selector("button[data-item-id^='phone:tel:']")
        if phone_element:
            phone = phone_element.get_attribute("data-item-id").split(":")[-1]
        
        address = "N/A"
        address_element = page.query_selector("button[data-item-id='address']")
        if address_element:
            address = address_element.inner_text().strip()
            
        website = "N/A"
        website_element = page.query_selector("a[data-item-id='authority']") or page.query_selector("a[aria-label^='Website']")
        if website_element:
            website = website_element.get_attribute("href")
            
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
        print(f"Extraction error: {e}")
        return None

def scrape_google_maps(search_query, max_results=10, on_progress=None):
    def update_progress(msg, pct=None, count=None):
        if on_progress:
            on_progress(msg, pct, count)

    with sync_playwright() as p:
        update_progress("Starting browser...", 5)
        # User agent to look more like a real browser
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=user_agent)
        page: Page = context.new_page()
        
        update_progress(f"Searching for: {search_query}", 10)
        try:
            page.goto("https://www.google.com/maps", wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
        except Exception as e:
            update_progress(f"Page load error: {e}", 0)
            browser.close()
            return []
        
        # Handle cookie consent
        try:
            consent_selectors = ["button:has-text('Accept all')", "button:has-text('I agree')", "text='Agree'"]
            for selector in consent_selectors:
                if page.query_selector(selector):
                    page.click(selector)
                    page.wait_for_load_state("load")
                    break
        except Exception: pass

        # Perform Search
        try:
            search_selector = "#searchboxinput"
            page.wait_for_selector(search_selector, timeout=15000)
            page.click(search_selector)
            page.fill(search_selector, search_query)
            time.sleep(1)
            
            search_button = "#searchbox-searchbutton"
            if page.query_selector(search_button):
                page.click(search_button)
            else:
                page.keyboard.press("Enter")
        except Exception as e:
            page.keyboard.type(search_query) 
            page.keyboard.press("Enter")
        
        update_progress("Waiting for results...", 20)
        try:
            # Check for results OR single page OR 'no results'
            page.wait_for_function('() => document.querySelector("div[role=\'feed\']") || document.querySelector("h1.DUwDvf") || document.body.innerText.includes("Google Maps can\'t find")', timeout=30000)
        except Exception:
            pass

        results = []
        seen_names = set()

        # Check for results or single page
        if page.query_selector("h1.DUwDvf") and not page.query_selector("div[role='feed']"):
            update_progress("Single result found, extracting...", 50)
            details = extract_details(page)
            if details:
                results.append(details)
            browser.close()
            return results

        # Results Feed Scrolling & Extraction
        start_time = time.time()
        while len(results) < max_results:
            if time.time() - start_time > 300: # 5 minute limit per query
                update_progress("Time limit reached.", 100)
                break

            feed = page.query_selector("div[role='feed']") # type: ignore
            if feed:
                feed.evaluate("el => el.scrollBy(0, 1500)")
                time.sleep(2)
            else:
                # If we have results but no feed visible, maps might be in a different state
                if results: break 
                
            items = page.query_selector_all("a.hfpxzc") # type: ignore
            
            if not items:
                # Still no items? Wait a bit more
                time.sleep(1)
                items = page.query_selector_all("a.hfpxzc") # type: ignore
                if not items: break

            for item in items:
                if len(results) >= max_results:
                    break
                
                try:
                    name = item.get_attribute("aria-label") or item.get_attribute("title")
                    if not name or name in seen_names: continue
                    
                    update_progress(f"Checking: {name}", int(20 + (len(results)/max_results)*80), len(results))
                    
                    # Open side panel
                    item.click()
                    time.sleep(2) # Side animation
                    
                    details = extract_details(page)
                    if details:
                        seen_names.add(details['name'])
                        results.append(details)
                    
                except Exception:
                    continue
            
            if "reached the end of the list" in str(page.content()).lower(): # type: ignore
                break

        update_progress("Scraping complete!", 100, len(results))
        browser.close()
        return results

if __name__ == "__main__":
    query = "Software companies in Lucknow"
    data = scrape_google_maps(query, max_results=5)
    if data:
        pd.DataFrame(data).to_csv("leads_lucknow.csv", index=False)
        print(f"Done. Saved {len(data)} leads.")
    else:
        print("No leads found.")
