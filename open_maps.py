from playwright.sync_api import sync_playwright

def open_maps_only():
    with sync_playwright() as p:
        # Launch browser in non-headless mode (visible)
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        print("Opening Google Maps...")
        page.goto("https://www.google.com/maps")
        
        print("Browser is open. Close the browser window when you are done.")
        
        # Keep the script running until the browser is closed manually
        # This allows the user to interact with the map
        try:
            page.wait_for_timeout(3600000) # Keep open for 1 hour or until closed
        except:
            pass
        
        browser.close()

if __name__ == "__main__":
    open_maps_only()
