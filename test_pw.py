from playwright.sync_api import sync_playwright
try:
    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(headless=True)
        print("Browser launched.")
        page = browser.new_page()
        print("Page opened. Loading Google...")
        page.goto("https://www.google.com", timeout=30000)
        print(f"Title: {page.title()}")
        browser.close()
except Exception as e:
    print(f"Error: {e}")
